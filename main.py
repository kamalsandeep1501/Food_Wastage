import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Food Waste Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Power BI Style CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; }

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: #10131f !important;
    font-family: 'DM Sans', sans-serif !important;
}

#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

.block-container {
    padding: 0.75rem 1.25rem 0.5rem 1.25rem !important;
    max-width: 100% !important;
}

[data-testid="stSidebar"] {
    background: #161929 !important;
    border-right: 1px solid #252b48 !important;
}
[data-testid="stSidebar"] * { color: #b0b8d1 !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label {
    color: #7b87b0 !important;
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.db-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.5rem 0 0.9rem 0;
    border-bottom: 1px solid #252b48;
    margin-bottom: 0.9rem;
}
.db-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 800;
    color: #e8ecff;
    letter-spacing: -0.01em;
}
.db-subtitle { font-size: 0.75rem; color: #555f82; margin-top: 2px; }
.db-dot { width: 8px; height: 8px; border-radius: 50%; background: #00cfff; box-shadow: 0 0 8px #00cfff88; }

.kpi-row { display: flex; gap: 0.75rem; margin-bottom: 0.9rem; }
.kpi-card {
    flex: 1;
    background: #161929;
    border: 1px solid #252b48;
    border-radius: 10px;
    padding: 1rem 1.1rem 0.85rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s;
}
.kpi-card:hover { border-color: #354070; }
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 10px 10px 0 0;
}
.kpi-card.blue::before  { background: linear-gradient(90deg,#00b4d8,#0077b6); }
.kpi-card.coral::before { background: linear-gradient(90deg,#ff6b6b,#d62828); }
.kpi-card.teal::before  { background: linear-gradient(90deg,#06d6a0,#028a5b); }

.kpi-label {
    font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.09em; color: #5a6490; margin-bottom: 0.45rem;
}
.kpi-value {
    font-family: 'Syne', sans-serif; font-size: 1.65rem; font-weight: 700;
    color: #e8ecff; line-height: 1;
}
.kpi-delta { font-size: 0.7rem; margin-top: 0.45rem; }
.kpi-icon  { position: absolute; right: 1rem; top: 1rem; font-size: 1.6rem; opacity: 0.18; }
.delta-up   { color: #ff6b6b; }
.delta-down { color: #06d6a0; }

.section-label {
    font-size: 0.65rem; font-weight: 700; letter-spacing: 0.12em;
    text-transform: uppercase; color: #3d4a6b;
    margin-bottom: 0.5rem; padding-left: 2px;
}

.insight-row { display: flex; gap: 0.5rem; margin-top: 0.7rem; flex-wrap: wrap; }
.pill {
    font-size: 0.68rem; padding: 0.25rem 0.65rem;
    border-radius: 20px; font-weight: 500;
}
.pill-red   { background: #2a1420; color: #ff6b6b; border: 1px solid #ff6b6b44; }
.pill-blue  { background: #0d2033; color: #00b4d8; border: 1px solid #00b4d844; }
.pill-teal  { background: #0a2420; color: #06d6a0; border: 1px solid #06d6a044; }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
CARD_BG  = "#161929"
GRID_CLR = "#1e2540"
TEXT     = "#b0b8d1"
COLORS   = ["#00b4d8","#ff6b6b","#06d6a0","#f4a261","#a8dadc","#e9c46a","#264653"]

def chart_layout(title, h=245):
    return dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=h,
        margin=dict(l=8, r=8, t=32, b=8),
        font=dict(family="DM Sans", size=10, color=TEXT),
        title=dict(text=title, font=dict(size=11, color="#7b8fc0"), x=0.01, xanchor="left"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=9)),
        xaxis=dict(gridcolor=GRID_CLR, linecolor=GRID_CLR, tickfont=dict(size=9)),
        yaxis=dict(gridcolor=GRID_CLR, linecolor=GRID_CLR, tickfont=dict(size=9)),
    )

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load():
    df = pd.read_csv(r"C:\Users\admin\Desktop\Food\hostel_food_dataset_500 (1).csv")
    df["is_weekend"] = df["is_weekend"].astype(str).str.lower().str.strip()
    day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    df["day"] = pd.Categorical(df["day"], categories=day_order, ordered=True)
    return df

df = load()

# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filters")
    sel_meal = st.multiselect("Meal Type", df["meal"].unique(), default=df["meal"].unique())
    sel_day  = st.multiselect(
        "Day of Week",
        ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
        default=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    )
    sel_wknd = st.selectbox("Period", ["All", "Weekend Only", "Weekdays Only"])
    st.markdown("---")
    st.markdown('<span style="font-size:0.7rem;color:#3d4a6b;">FOOD WASTE INTELLIGENCE v2.0</span>',
                unsafe_allow_html=True)

# ── Apply Filters ─────────────────────────────────────────────────────────────
data = df[df["meal"].isin(sel_meal) & df["day"].isin(sel_day)].copy()
if sel_wknd == "Weekend Only":
    data = data[data["is_weekend"] == "yes"]
elif sel_wknd == "Weekdays Only":
    data = data[data["is_weekend"] == "no"]

if data.empty:
    st.warning("No data for selected filters.")
    st.stop()

# ── KPI Calculations ──────────────────────────────────────────────────────────
total_waste    = data["food_wasted_kg"].sum()
total_cost     = data["cost_loss"].sum()
total_prepared = data["food_prepared_kg"].sum()
total_consumed = data["food_consumed_kg"].sum()
efficiency     = (total_consumed / total_prepared * 100) if total_prepared else 0
waste_pct      = (total_waste / total_prepared * 100) if total_prepared else 0

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="db-header">
  <div class="db-dot"></div>
  <div>
    <div class="db-title">🍽 Food Waste Analytics Dashboard</div>
    <div class="db-subtitle">Hostel Cafeteria · Real-time Analytics Dashboard</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="kpi-row">

  <div class="kpi-card blue">
    <div class="kpi-icon">🗑️</div>
    <div class="kpi-label">Total Food Wasted</div>
    <div class="kpi-value">{total_waste:,.1f} <span style="font-size:0.85rem;color:#5a6490">kg</span></div>
    <div class="kpi-delta delta-up">▲ {waste_pct:.1f}% of total prepared</div>
  </div>

  <div class="kpi-card coral">
    <div class="kpi-icon">💸</div>
    <div class="kpi-label">Cost Loss</div>
    <div class="kpi-value">₹{total_cost:,.0f}</div>
    <div class="kpi-delta delta-up">▲ ₹{(total_cost / len(data)):.1f} avg per meal</div>
  </div>

  <div class="kpi-card teal">
    <div class="kpi-icon">📦</div>
    <div class="kpi-label">Food Efficiency</div>
    <div class="kpi-value">{efficiency:.1f}<span style="font-size:0.85rem;color:#5a6490">%</span></div>
    <div class="kpi-delta delta-down">▼ {100 - efficiency:.1f}% not consumed</div>
  </div>

</div>
""", unsafe_allow_html=True)

# ── Section Label ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Analytics Overview</div>', unsafe_allow_html=True)

# ── Row 1: Waste by Meal | Waste by Day ──────────────────────────────────────
r1c1, r1c2 = st.columns(2, gap="small")

with r1c1:
    meal_df = data.groupby("meal")["food_wasted_kg"].mean().reset_index()
    fig = go.Figure(go.Bar(
        x=meal_df["meal"], y=meal_df["food_wasted_kg"],
        marker=dict(color=COLORS[:len(meal_df)], line=dict(width=0)),
        text=meal_df["food_wasted_kg"].round(1),
        textposition="outside",
        textfont=dict(size=9, color=TEXT)
    ))
    fig.update_layout(**chart_layout("Avg Waste by Meal Type (kg)"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with r1c2:
    day_df = data.groupby("day", observed=True)["food_wasted_kg"].mean().reset_index()
    fig = go.Figure(go.Scatter(
        x=day_df["day"].astype(str), y=day_df["food_wasted_kg"],
        mode="lines+markers",
        line=dict(color="#00b4d8", width=2.5),
        marker=dict(size=6, color="#00b4d8", line=dict(width=1.5, color="#10131f")),
        fill="tozeroy",
        fillcolor="rgba(0,180,216,0.08)"
    ))
    fig.update_layout(**chart_layout("Waste Trend Across Week (kg)"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# ── Row 2: Top 10 Items | Feedback vs Waste ──────────────────────────────────
r2c1, r2c2 = st.columns(2, gap="small")

with r2c1:
    top10 = (data.groupby("main_dish")["food_wasted_kg"].sum()
                 .reset_index()
                 .sort_values("food_wasted_kg", ascending=True)
                 .tail(10))
    fig = go.Figure(go.Bar(
        y=top10["main_dish"], x=top10["food_wasted_kg"],
        orientation="h",
        marker=dict(
            color=top10["food_wasted_kg"],
            colorscale=[[0,"#0d2033"],[0.5,"#0077b6"],[1,"#ff6b6b"]],
            line=dict(width=0)
        ),
        text=top10["food_wasted_kg"].round(1),
        textposition="outside",
        textfont=dict(size=8, color=TEXT)
    ))
    fig.update_layout(**chart_layout("Top 10 Most Wasted Food Items"))
    fig.update_yaxes(tickfont=dict(size=8))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with r2c2:
    sample = data.sample(min(300, len(data)), random_state=42)
    fig = px.scatter(
        sample, x="feedback_rating", y="food_wasted_kg",
        color="meal", color_discrete_sequence=COLORS,
        opacity=0.65
    )
    fig.update_traces(marker=dict(size=5))
    fig.update_layout(**chart_layout("Feedback Rating vs Food Waste"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# ── Row 3: Cost Loss by Item | Weekend Donut ─────────────────────────────────
r3c1, r3c2 = st.columns([3, 2], gap="small")

with r3c1:
    cost_dish = (data.groupby("main_dish")["cost_loss"].sum()
                     .reset_index()
                     .sort_values("cost_loss", ascending=False)
                     .head(8))
    fig = go.Figure(go.Bar(
        x=cost_dish["main_dish"], y=cost_dish["cost_loss"],
        marker=dict(
            color=cost_dish["cost_loss"],
            colorscale=[[0,"#0d2033"],[0.5,"#d62828"],[1,"#ff6b6b"]],
            line=dict(width=0)
        ),
        text=["₹" + f"{v:,.0f}" for v in cost_dish["cost_loss"]],
        textposition="outside",
        textfont=dict(size=8, color=TEXT)
    ))
    fig.update_layout(**chart_layout("Top 8 Highest Cost-Loss Food Items (₹)"))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
