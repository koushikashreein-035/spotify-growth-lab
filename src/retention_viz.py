import pandas as pd
import plotly.express as px

# Load retention data
retention = pd.read_csv('data/retention_pct.csv')

# Pivot for heatmap (cohorts on Y, weeks on X)
heatmap_df = retention.pivot(index='cohort_week', columns='week_num', values='retention_rate')

# Create Plotly heatmap
fig = px.imshow(
    heatmap_df,
    labels=dict(x="Week", y="Cohort Start Week", color="Retention Rate"),
    x=heatmap_df.columns,
    y=heatmap_df.index,
    color_continuous_scale='Viridis',
    text_auto=".2f"
)

fig.update_layout(
    title="Cohort Retention Heatmap",
    xaxis_title="Week Number",
    yaxis_title="Cohort Start Week",
    yaxis=dict(autorange="reversed")  # latest cohort at bottom
)

fig.show()
