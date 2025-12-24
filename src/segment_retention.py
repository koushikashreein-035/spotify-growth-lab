import pandas as pd

# Load events
events = pd.read_csv('data/spotify_events.csv')
events['timestamp'] = pd.to_datetime(events['timestamp'])

# ----------------------------------
# Create user engagement segments
# ----------------------------------
user_saves = (
    events[events['event_type'] == 'save']
    .groupby('user_id')
    .size()
    .reset_index(name='save_count')
)

def segment_user(x):
    if x >= 20:
        return 'High'
    elif x >= 5:
        return 'Medium'
    else:
        return 'Low'

user_saves['segment'] = user_saves['save_count'].apply(segment_user)

# ----------------------------------
# Cohort creation
# ----------------------------------
events['event_week'] = events['timestamp'].dt.to_period('W').apply(lambda r: r.start_time)

cohort = (
    events.groupby('user_id')['event_week']
    .min()
    .reset_index()
    .rename(columns={'event_week': 'cohort_week'})
)

events = events.merge(cohort, on='user_id')
events = events.merge(user_saves[['user_id', 'segment']], on='user_id')

events['week_num'] = (
    (events['event_week'] - events['cohort_week']).dt.days // 7
)

# ----------------------------------
# Retention per segment
# ----------------------------------
retention = (
    events.groupby(['segment', 'cohort_week', 'week_num'])['user_id']
    .nunique()
    .reset_index()
)

retention['retention_rate'] = (
    retention.groupby(['segment', 'cohort_week'])['user_id']
    .transform(lambda x: x / x.iloc[0])
)

print("\nSegmented Retention:")
print(retention.head(12))
