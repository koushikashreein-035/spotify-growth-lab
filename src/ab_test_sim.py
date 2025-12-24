import pandas as pd
from scipy import stats
import numpy as np

# Load events with cohort info
events = pd.read_csv('data/spotify_events.csv')

# Convert timestamp
events['timestamp'] = pd.to_datetime(events['timestamp'])

# Create week column
events['week'] = events['timestamp'].dt.to_period('W').apply(lambda x: x.start_time)

# Assign A/B groups randomly (50/50)
np.random.seed(42)  # reproducible
user_groups = pd.DataFrame({
    'user_id': events['user_id'].unique()
})
user_groups['group'] = np.random.choice(['control', 'treatment'], size=len(user_groups))

# Merge group back to events
events = events.merge(user_groups, on='user_id', how='left')

# Count weekly saves per user
events['event_save'] = (events['event_type'] == 'save').astype(int)
weekly_saves = events.groupby(['user_id', 'group'])['event_save'].sum().reset_index()

# Calculate average retention/save per group
group_summary = weekly_saves.groupby('group')['event_save'].mean().reset_index()
print("Average saves per user per group:")
print(group_summary)

# T-test between control and treatment
control = weekly_saves[weekly_saves['group']=='control']['event_save']
treatment = weekly_saves[weekly_saves['group']=='treatment']['event_save']

t_stat, p_value = stats.ttest_ind(treatment, control)
print(f"\nT-statistic: {t_stat:.3f}, p-value: {p_value:.4f}")

# Retention lift %
lift = (treatment.mean() - control.mean()) / control.mean() * 100
print(f"Retention lift: {lift:.2f}%")
