import json
from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app.main import create_app

ROOT = Path(__file__).resolve().parents[1]


def test_task_2_31_admin_rbac_and_audit_context() -> None:
    from services.api.app.modules.admin.repository import AdminRepository

    client = TestClient(create_app())
    response = client.post(
        "/api/v1/admin/config/gameplay/publish",
        headers={"x-admin-user": "admin_header"},
        json={
            "operator_id": "admin_header",
            "version": "v_admin_audit",
            "schema_json": {"type": "object"},
            "value_json": {"flag": True},
            "gray_rule": {},
        },
    )

    assert response.status_code == 200
    assert response.headers["x-admin-user"] == "admin_header"
    assert any(
        event["operator_id"] == "admin_header" and event["action"] == "config_publish"
        for event in AdminRepository().list_audit_events()
    )


def test_task_2_32_daily_jobs_return_observable_results() -> None:
    from services.worker.daily_jobs import daily_level_activation_job, leaderboard_snapshot_job

    activation = daily_level_activation_job("2026-07-08")
    snapshot = leaderboard_snapshot_job("2026-07-08")

    assert {"job", "status", "trace_id"} <= set(activation)
    assert activation["job"] == "daily_level_activation"
    assert snapshot["job"] == "leaderboard_snapshot"


def test_task_2_33_fallback_policy_keeps_main_flow_available() -> None:
    from services.api.app.modules.config.service import FallbackPolicyService

    fallback = FallbackPolicyService()
    cached_level = {"level_id": "cached_daily", "level_version": "v1"}

    assert fallback.today_level_fetch_failed(cached_level)["level_id"] == "cached_daily"
    assert fallback.ad_no_fill("rewarded_prop")["action"] == "use_free_quota"
    assert fallback.leaderboard_failed()["items"] == []


def test_task_2_34_openapi_snapshot_matches_current_app() -> None:
    from scripts.export_openapi_snapshot import export_openapi_snapshot

    snapshot_path = export_openapi_snapshot()
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))

    assert snapshot_path == ROOT / "services" / "api" / "openapi.snapshot.json"
    assert "/api/v1/auth/wechat-login" in snapshot["paths"]
    assert "/api/v1/game/sessions" in snapshot["paths"]
    assert "/api/v1/game/today-level" in snapshot["paths"]
