import time
import json
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from traffic_logger import RequestRecord, log_request
from feature_extractor import extract_session_features
from anomaly_scorer import AnomalyScorer
from config import SESSION_WINDOW_SEC, REDIS_URL, SLACK_WEBHOOK
import httpx
import redis.asyncio as redis

scorer = AnomalyScorer()
r = redis.from_url(REDIS_URL)

_session_store: dict = {}


async def _update_session(session_id: str, record: RequestRecord):
    if session_id not in _session_store:
        _session_store[session_id] = []
    _session_store[session_id].append(record)

    # Keep only the last 200 requests per session
    if len(_session_store[session_id]) > 200:
        _session_store[session_id] = _session_store[session_id][-200:]

    # Score once we have at least 5 requests
    if len(_session_store[session_id]) < 5:
        return

    records = [vars(r) for r in _session_store[session_id]]
    features = extract_session_features(records)

    if features and scorer.is_agent(features):
        await _alert_slack(session_id, features)
        await r.setex(f"block:{session_id}", 3600, "1")


async def _alert_slack(session_id: str, features: dict):
    payload = {
        "text": (
            f":rotating_light: *AI Agent Detected*\n"
            f"Session: `{session_id}`\n"
            f"Timing CV: `{features.get('timing_cv', 0):.3f}` "
            f"(agents < 0.15)\n"
            f"Coverage Rate: `{features.get('coverage_rate', 0):.3f}` "
            f"(agents > 0.85)\n"
            f"Sub-50ms Rate: `{features.get('sub_50ms_rate', 0):.3f}`\n"
            f"Total Requests: `{features.get('total_requests', 0)}`"
        )
    }
    async with httpx.AsyncClient() as client:
        await client.post(SLACK_WEBHOOK, json=payload)


class AnomalyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        t0 = time.time()
        resp = await call_next(request)
        ms = (time.time() - t0) * 1000

        sid = request.cookies.get("session_id", request.client.host)

        rec = RequestRecord(
            session_id=sid,
            timestamp=t0,
            method=request.method,
            path=request.url.path,
            status_code=resp.status_code,
            response_ms=ms,
            user_agent=request.headers.get("user-agent", ""),
            ip=request.client.host,
            headers_hash=str(
                hash(str(sorted(request.headers.keys())))
            )[:8],
            payload_size=int(
                request.headers.get("content-length", 0)
            ),
            is_auth="authorization" in request.headers,
        )

        log_request(rec)
        await _update_session(sid, rec)
        return resp