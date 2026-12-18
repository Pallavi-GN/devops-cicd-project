"""Small Flask API instrumented for Prometheus."""
import os
import time

from flask import Flask, Response, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

REQUESTS = Counter("app_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("app_request_latency_seconds", "Request latency", ["endpoint"])

ITEMS = {}


@app.before_request
def _start_timer():
    request._start = time.time()


@app.after_request
def _record(resp):
    endpoint = request.endpoint or "unknown"
    LATENCY.labels(endpoint).observe(time.time() - getattr(request, "_start", time.time()))
    REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
    return resp


@app.get("/")
def index():
    return jsonify(message="Hello from the DevOps project", version=os.getenv("APP_VERSION", "dev"))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/items")
def list_items():
    return jsonify(ITEMS)


@app.post("/items")
def create_item():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name:
        return jsonify(error="name is required"), 400
    item_id = str(len(ITEMS) + 1)
    ITEMS[item_id] = {"id": item_id, "name": name}
    return jsonify(ITEMS[item_id]), 201


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
