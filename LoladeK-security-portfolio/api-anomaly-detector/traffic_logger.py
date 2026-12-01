# traffic_logger.py — Part 1: imports and RequestRecord
import json, time, hashlib
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional
from config import LOG_FILE
@dataclass
class RequestRecord:
    session_id: str
    timestamp: float
    method: str
    path: str
    status_code: int
    response_ms: float
    user_agent: str
    ip: str
    headers_hash: str
    payload_size: int
    is_auth: bool

# logger functions 
# This turns the header into a 8 char fingerprint : Every browser sends a specific header, AI Agents might mimic this but the fingerprint will detect weather its real or not 
def hash_headers(headers:dict) -> str:
    keys = ','.join(sorted(headers.keys()))
    return hashlib.md5(keys.encode()).hexdigest()[:8]

def log_request(record : RequestRecord):
    with open(LOG_FILE, 'a') as f: 
        f.write(json.dumps(asdict(record)) + '\n')

def load_logs() -> list[dict]:
    records = []
    try:
        with open(LOG_FILE) as f:
            for line in f: 
                records.append(json.loads(line))
    except FileNotFoundError:
        pass
    return records

