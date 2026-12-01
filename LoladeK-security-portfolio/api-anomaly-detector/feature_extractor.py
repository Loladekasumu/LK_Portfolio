# feature_extractor.py — Part 1: timing features
import numpy as np
import pandas as pd
from collections import Counter
from typing import List
from traffic_logger import RequestRecord

def extract_session_features(records: List[dict]) -> dict:
    if len(records) < 2:
        return {}
    df = pd.DataFrame(records)
    df = df.sort_values('timestamp')
    # --- Timing features ---
    gaps = df['timestamp'].diff().dropna() * 1000 # ms
    timing_mean = gaps.mean()
    timing_std = gaps.std()
    timing_cv = timing_std / timing_mean if timing_mean > 0 else 0
    timing_min = gaps.min()
    sub_50ms_rate = (gaps < 50).mean() # fraction under 50ms

    # --- Endpoint coverage ---
    unique_paths = df['path'].nunique()
    total_reqs = len(df)
    coverage_rate = unique_paths / total_reqs
    path_entropy = _entropy(df['path'].value_counts(normalize=True))
    # --- User-agent variance ---
    ua_unique = df['user_agent'].nunique()
    # --- Header ordering consistency ---
    hdr_hashes = df['headers_hash'].value_counts(normalize=True)
    hdr_entropy = _entropy(hdr_hashes)
    return {
    'timing_mean_ms': timing_mean,
    'timing_cv': timing_cv,
    'timing_min_ms': timing_min,
    'sub_50ms_rate': sub_50ms_rate,
    'coverage_rate': coverage_rate,
    'path_entropy': path_entropy,
    'ua_unique': ua_unique,
    'hdr_entropy': hdr_entropy,
    'total_requests': total_reqs,
    }
def _entropy(probs) -> float:
    return -sum(p * np.log2(p) for p in probs if p > 0)