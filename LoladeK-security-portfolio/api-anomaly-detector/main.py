from fastapi import FastAPI
from middleware import AnomalyMiddleware

app = FastAPI(title="API Anomaly Detector")

app.add_middleware(AnomalyMiddleware)

@app.get("/api/v1/endpoint{n}")
async def fake_endpoint(n: int):
    return {"endpoint": n, "status": "ok"}

@app.get("/")
async def root():
    return {"status": "running"}

@app.get("/dashboard")
async def dashboard():
    return {"page": "dashboard"}

@app.get("/profile")
async def profile():
    return {"page": "profile"}

@app.get("/api/v1/users")
async def users():
    return {"users": ["alice", "bob"]}

@app.get("/api/v1/admin")
async def admin():
    return {"role": "admin"}