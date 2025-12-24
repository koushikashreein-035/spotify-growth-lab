import pandas as pd

# Load data
events = pd.read_csv('data/spotify_events.csv')

# Convert timestamp to datetime
events['timestamp'] = pd.to_datetime(events['timestamp'])

# Create week column as week start date (not range)
events['week'] = events['timestamp'].dt.to_period('W').apply(lambda x: x.start_time)

# Count weekly active users
weekly_active_users = (
    events.groupby('week')['user_id']
    .nunique()
    .reset_index(name='active_users')
)

print("Weekly Active Users:")
print(weekly_active_users.head(), "\n")

# Find each user's first week (cohort)
user_first_week = (
    events.groupby('user_id')['week']
    .min()
    .reset_index(name='cohort_week')
)

print("User First Week (Cohort):")
print(user_first_week.head(), "\n")

# Merge cohort info back to events
events_with_cohort = events.merge(
    user_first_week,
    on='user_id',
    how='left'
)

print("Events with Cohort Info:")
print(events_with_cohort[['user_id', 'week', 'cohort_week']].head(), "\n")

# Convert cohort_week and week to string for safe indexing
events_with_cohort['cohort_week'] = events_with_cohort['cohort_week'].astype(str)
events_with_cohort['week'] = events_with_cohort['week'].astype(str)

# Count active users per cohort per week
retention_counts = (
    events_with_cohort
    .groupby(['cohort_week', 'week'])['user_id']
    .nunique()
    .reset_index()
    .rename(columns={'week': 'week_num'})
)

print("Retention Counts:")
print(retention_counts.head(), "\n")

# Calculate cohort sizes (week 0 users)
cohort_sizes = (
    retention_counts[retention_counts['week_num'] == retention_counts['week_num'].min()]
    .copy()
)
cohort_sizes = cohort_sizes.set_index('cohort_week')['user_id']

# Merge sizes back to calculate retention %
retention_pct = retention_counts.copy()
retention_pct['retention_rate'] = retention_pct.apply(
    lambda row: row['user_id'] / cohort_sizes.get(row['cohort_week'], row['user_id']),
    axis=1
)


print("Retention % per Cohort per Week:")
print(retention_pct.head(), "\n")

# OPTIONAL: save retention table
retention_pct.to_csv('data/retention_pct.csv', index=False)
