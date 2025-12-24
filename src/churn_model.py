import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import shap

# Load events
events = pd.read_csv('data/spotify_events.csv')

# Convert timestamp
events['timestamp'] = pd.to_datetime(events['timestamp'])

# Feature engineering
# Count saves per user
user_features = events.groupby('user_id').agg(
    saves=('event_type', lambda x: (x=='save').sum()),
    plays=('event_type', lambda x: (x=='play').sum()),
    skips=('event_type', lambda x: (x=='skip').sum())
).reset_index()

# Label: churn if no save in last 30 days
latest_date = events['timestamp'].max()
user_last_save = events[events['event_type']=='save'].groupby('user_id')['timestamp'].max().reset_index()
user_last_save['churn'] = (latest_date - user_last_save['timestamp']).dt.days > 30

# Merge features + label
data = user_features.merge(user_last_save[['user_id','churn']], on='user_id', how='left')
data['churn'] = data['churn'].fillna(True)  # users with no saves are churned

# Train/test split
X = data[['saves','plays','skips']]
y = data['churn'].astype(int)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train XGBoost model
model = XGBClassifier(use_label_encoder=False, eval_metric='logloss')
model.fit(X_train, y_train)

# Predictions & evaluation
y_pred_prob = model.predict_proba(X_test)[:,1]
auc = roc_auc_score(y_test, y_pred_prob)
print(f"Churn model AUC: {auc:.2f}")

# SHAP explanation
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# Summary plot (requires browser or notebook)
shap.summary_plot(shap_values, X_test)
