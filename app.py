import streamlit as st
import pandas as pd
import plotly.express as px

# ------------------ PAGE CONFIG ------------------
st.set_page_config(
    page_title="Spotify Growth Analytics",
    page_icon="🎧",
    layout="wide"
)

# ------------------ CUSTOM CSS ------------------
st.markdown("""
<style>
body {
    background-color: #0E1117;
    color: white;
}
.metric-label {
    font-size: 14px;
    color: #A0A0A0;
}
.metric-value {
    font-size: 32px;
    font-weight: bold;
}
.section {
    margin-top: 30px;
}
</style>
""", unsafe_allow_html=True)

# ------------------ TITLE ------------------
st.title("Spotify Growth Analytics Dashboard")
st.caption("Cohort Retention • Engagement • Product Insights")

st.divider()

# ------------------ LOAD DATA ------------------
@st.cache_data
def load_data():
    return pd.read_csv("data/retention_metrics.csv")

df = load_data()

# ------------------ KPI METRICS ------------------
st.subheader("Key Metrics")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown('<p class="metric-label">Total Cohorts</p>', unsafe_allow_html=True)
    st.markdown(f'<p class="metric-value">{df["cohort_week"].nunique()}</p>', unsafe_allow_html=True)

with col2:
    st.markdown('<p class="metric-label">Avg Week 1 Retention</p>', unsafe_allow_html=True)
    week1 = df[df["week_num"] == 1]["retention_rate"].mean()
    st.markdown(f'<p class="metric-value">{week1:.2%}</p>', unsafe_allow_html=True)

with col3:
    st.markdown('<p class="metric-label">Best Cohort Retention</p>', unsafe_allow_html=True)
    best = df.groupby("cohort_week")["retention_rate"].max().max()
    st.markdown(f'<p class="metric-value">{best:.2%}</p>', unsafe_allow_html=True)

# ------------------ RETENTION CURVE ------------------
st.divider()
st.subheader("Retention Curve by Cohort")

selected_cohort = st.selectbox(
    "Select Cohort Week",
    sorted(df["cohort_week"].unique())
)

cohort_df = df[df["cohort_week"] == selected_cohort]

fig = px.line(
    cohort_df,
    x="week_num",
    y="retention_rate",
    markers=True,
    title=f"Retention Curve – Cohort {selected_cohort}"
)

fig.update_layout(
    yaxis_tickformat=".0%",
    plot_bgcolor="#0E1117",
    paper_bgcolor="#0E1117",
    font=dict(color="white")
)

st.plotly_chart(fig, use_container_width=True)

# ------------------ DATA TABLE ------------------
st.divider()
st.subheader("Retention Data")

st.dataframe(
    cohort_df.style.format({"retention_rate": "{:.2%}"}),
    use_container_width=True
)

# ------------------ PRODUCT INSIGHTS ------------------
st.divider()
st.subheader("Product Insight")

st.markdown("""
**What we observe**
- Retention drops sharply after Week 1
- Early engagement is the strongest predictor of long-term retention

**Why this matters**
- Users who fail to activate early are unlikely to return
- Improving first-week experience compounds long-term growth

**Recommended Actions**
- Optimize onboarding for saves & follows
- Trigger nudges for low-engagement users
- Run A/B tests on first-week engagement flows
""")

# ------------------ FOOTER ------------------
st.divider()
st.caption("Built as a Product Analytics Case Study • Not a toy dashboard")


