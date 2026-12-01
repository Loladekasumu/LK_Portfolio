import joblib, json
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from config import ANOMALY_THRESHOLD
FEATURE_COLS = [
'timing_mean_ms', 'timing_cv', 'timing_min_ms',
'sub_50ms_rate', 'coverage_rate', 'path_entropy',
'ua_unique', 'hdr_entropy', 'total_requests'
]

class AnomalyScorer:
    def __init__(self):
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.scaler = StandardScaler()
        self.trained = False
    def train(self, features_list: list[dict]):
        df = pd.DataFrame(features_list)[FEATURE_COLS].fillna(0)
        X = self.scaler.fit_transform(df)
        self.model.fit(X)
        self.trained = True
        joblib.dump({'model': self.model, 'scaler': self.scaler}, 'model.pkl')
        print(f'[+] Model trained on {len(df)} sessions')

    # anomaly_scorer.py — Part 2: scoring and alerting
    def score(self, features: dict) -> float:
        if not self.trained:
            self.load()
        row = [features.get(c, 0) for c in FEATURE_COLS]
        X = self.scaler.transform([row])
        raw = self.model.score_samples(X)[0]
        # Normalize: more negative = more anomalous, map to 0-1
        score = max(0, min(1, 1 - (raw + 0.5) / 0.5))
        return round(score, 4)
    
    def is_agent(self, features: dict) -> bool:
        return self.score(features) >= ANOMALY_THRESHOLD
    def load(self):
        data = joblib.load('model.pkl')
        self.model = data['model']
        self.scaler = data['scaler']
        self.trained = True