import pandas as pd
import numpy as np

# Generate synthetic user events
np.random.seed(42)  # for reproducibility
events_df = pd.DataFrame({
    'user_id': np.random.choice(5000, 100000),
    'timestamp': pd.date_range('2025-01-01', periods=100000, freq='5T'),
    'event_type': np.random.choice(['play', 'save', 'skip'], 100000),
    'playlist_id': np.random.randint(1, 101, 100000),
    'device': np.random.choice(['Android', 'iOS'], 100000),
    'experiment_group': np.random.choice(['control', 'smart_shuffle'], 100000)
})

# Save to CSV
events_df.to_csv('data/spotify_events.csv', index=False)

print("Data generated and saved")
