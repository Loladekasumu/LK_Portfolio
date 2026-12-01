import os 
from dotenv import load_dotenv
load_dotenv()

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
SLACK_WEBHOOK = os.getenv('SLACK_WEBHOOK_URL', '')
ANOMALY_THRESHOLD = float(os.getenv('ANOMALY_THRESHOLD', '0.75'))
SESSION_WINDOW_SEC = int(os.getenv('SESSION_WINDOW_SEC', '300'))
MIN_REQUESTS = int(os.getenv('MIN_REQUESTS', '5'))
TIMING_THRESHOLD_MS = float(os.getenv('TIMING_THRESHOLD_MS', '50.0'))
LOG_FILE = os.getenv('LOG_FILE', 'traffic.jsonl')