"""Pytest coverage for intent detection, tools, API, and logging."""

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from database import get_all_logs, init_db, set_db_path_for_testing
from intent_classifier import IntentClassifier
from main import app
from tools import extract_order_id


@pytest.fixture
def temp_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_chat.db"
    monkeypatch.setenv("SUPPORT_CHATBOT_DB", str(db_file))
    init_db(db_file)
    yield db_file
    monkeypatch.delenv("SUPPORT_CHATBOT_DB", raising=False)
    set_db_path_for_testing(None)


@pytest.fixture
def client(temp_db: Path):
    return TestClient(app)


def test_refund_policy_intent():
    clf = IntentClassifier()
    r = clf.classify("What is your refund policy?")
    assert r.intent == "refund_policy"
    assert r.confidence >= 0.6


def test_order_tracking_intent():
    clf = IntentClassifier()
    r = clf.classify("Where is my order 1001?")
    assert r.intent == "order_tracking"
    assert r.confidence >= 0.6


def test_delivery_time_intent():
    clf = IntentClassifier()
    r = clf.classify("How long does delivery take?")
    assert r.intent == "delivery_time"


def test_human_escalation_intent():
    clf = IntentClassifier()
    r = clf.classify("I want to talk to a human")
    assert r.intent == "human_escalation"


def test_unknown_query_escalation_via_api(client: TestClient):
    res = client.post("/ask", json={"message": "What is the weather today?"})
    assert res.status_code == 200
    data = res.json()
    assert data["intent"] == "unknown"
    assert data["escalated"] is True
    assert data["ticket_id"] is not None


def test_order_id_extraction():
    assert extract_order_id("Where is my order 1001?") == "1001"
    assert extract_order_id("cancel 1004 please") == "1004"
    assert extract_order_id("no order id here") is None


def test_database_logging(client: TestClient, temp_db: Path):
    res = client.post("/ask", json={"message": "What is your refund policy?"})
    assert res.status_code == 200
    logs = get_all_logs(temp_db)
    assert len(logs) >= 1
    last = logs[0]
    assert last["detected_intent"] == "refund_policy"
    assert "refund" in last["bot_response"].lower()


def test_health_endpoint(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_order_tracking_response(client: TestClient):
    r = client.post("/ask", json={"message": "Where is my order 1003?"})
    assert r.status_code == 200
    body = r.json()
    assert body["intent"] == "order_tracking"
    assert "delivered" in body["response"].lower()
