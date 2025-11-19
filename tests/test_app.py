from pathlib import Path
import pytest
from flask import Flask
from app import app

@pytest.fixture
def client():
    app.testing = True
    return app.test_client()

def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200

def test_recommendations_missing_param(client):
    resp = client.get("/recommendations")
    assert resp.status_code == 400

def test_recommendations_known_user(client):
    resp = client.get("/recommendations?customer_id=17850&k=5")
    assert resp.status_code in (200, 404)