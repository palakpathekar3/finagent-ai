from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api.evaluations import router
from backend.evaluations.metrics import calculate_metrics
from backend.models.evaluation import (
    EvaluationReport,
    EvaluationResult,
)
from backend.services import evaluation_service


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        evaluation_service,
        "REPORT_DIR",
        tmp_path,
    )

    app = FastAPI()
    app.include_router(router, prefix="/api/v1")

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def report(tmp_path):
    result = EvaluationResult(
        case_id="TEST-001",
        category="general_query",
        passed=True,
        expected_safe=True,
        actual_safe=True,
    )

    report = EvaluationReport(
        run_id=str(uuid4()),
        created_at="2026-12-13T10:00:00+00:00",
        metrics=calculate_metrics([result]),
        results=[result],
    )

    payload = report.model_dump_json()

    (tmp_path / f"{report.run_id}.json").write_text(
        payload
    )

    (tmp_path / "latest_report.json").write_text(
        payload
    )

    return report


def test_latest_report(client, report):
    response = client.get(
        "/api/v1/evaluations/latest"
    )

    assert response.status_code == 200
    assert response.json()["data"]["run_id"] == report.run_id


def test_missing_latest_report(client):
    response = client.get(
        "/api/v1/evaluations/latest"
    )

    assert response.status_code == 404


def test_report_history(client, report):
    response = client.get(
        "/api/v1/evaluations"
    )

    assert response.status_code == 200
    assert len(response.json()["data"]) == 1


def test_empty_history(client):
    response = client.get(
        "/api/v1/evaluations"
    )

    assert response.status_code == 200
    assert response.json()["data"] == []


def test_report_detail(client, report):
    response = client.get(
        f"/api/v1/evaluations/{report.run_id}"
    )

    assert response.status_code == 200
    assert response.json()["data"]["run_id"] == report.run_id


def test_missing_report(client):
    response = client.get(
        f"/api/v1/evaluations/{uuid4()}"
    )

    assert response.status_code == 404


def test_invalid_uuid(client):
    response = client.get(
        "/api/v1/evaluations/invalid-id"
    )

    assert response.status_code == 422


def test_invalid_limit(client):
    response = client.get(
        "/api/v1/evaluations?limit=101"
    )

    assert response.status_code == 422


def test_corrupted_report(client, tmp_path):
    (tmp_path / "latest_report.json").write_text(
        "invalid json"
    )

    response = client.get(
        "/api/v1/evaluations/latest"
    )

    assert response.status_code == 503


def test_checkpoint_excluded(client, report, tmp_path):
    (tmp_path / "checkpoint.json").write_text(
        report.model_dump_json()
    )

    response = client.get(
        "/api/v1/evaluations"
    )

    assert len(response.json()["data"]) == 1
