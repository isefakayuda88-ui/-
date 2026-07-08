import pytest
from fastapi.testclient import TestClient

from services.api.app.main import create_app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


def test_task_2_1_trace_id_and_business_error_shape(client: TestClient) -> None:
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.headers["x-trace-id"]
    assert health.json()["trace_id"] == health.headers["x-trace-id"]

    missing_config = client.get("/api/v1/config/bundle", params={"namespace": "missing"})
    payload = missing_config.json()
    assert missing_config.status_code == 404
    assert payload["trace_id"] == missing_config.headers["x-trace-id"]
    assert payload["error"]["code"] == "CONFIG_NOT_FOUND"
    assert "Traceback" not in str(payload)


def test_task_2_2_mock_wechat_login_returns_tokens_and_profile(client: TestClient) -> None:
    response = client.post("/api/v1/auth/wechat-login", json={"code": "local_code"})

    assert response.status_code == 200
    body = response.json()
    data = body["data"]
    assert body["trace_id"]
    assert data["access_token"].startswith("mock_access_")
    assert data["refresh_token"].startswith("mock_refresh_")
    assert data["user_profile"]["user_id"]
    assert data["user_profile"]["province_source"] == "mock"


def test_task_2_3_config_bundle_uses_hot_cache(client: TestClient) -> None:
    first = client.get("/api/v1/config/bundle", params={"namespace": "gameplay"})
    second = client.get("/api/v1/config/bundle", params={"namespace": "gameplay"})

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.headers["x-config-cache"] == "miss"
    assert second.headers["x-config-cache"] == "hit"

    bundle = first.json()["data"]
    assert bundle["namespace"] == "gameplay"
    assert bundle["version"] == "v1"
    assert bundle["checksum"]
    assert bundle["effective_at"]
    assert bundle["value_json"]["rule_profile"]["slot_capacity"] == 7
    assert bundle["value_json"]["rule_profile"]["match_count"] == 3


def test_task_2_4_config_publish_and_rollback_keep_history(client: TestClient) -> None:
    publish = client.post(
        "/api/v1/admin/config/gameplay/publish",
        json={
            "operator_id": "admin_local",
            "version": "v_test",
            "schema_json": {
                "type": "object",
                "required": ["slot_capacity"],
                "properties": {"slot_capacity": {"type": "integer"}},
            },
            "value_json": {"slot_capacity": 8},
            "gray_rule": {"percent": 10},
        },
    )

    assert publish.status_code == 200
    assert publish.json()["data"]["version"] == "v_test"

    invalid = client.post(
        "/api/v1/admin/config/gameplay/publish",
        json={
            "operator_id": "admin_local",
            "version": "v_bad",
            "schema_json": {
                "type": "object",
                "required": ["slot_capacity"],
                "properties": {"slot_capacity": {"type": "integer"}},
            },
            "value_json": {"slot_capacity": "eight"},
            "gray_rule": {},
        },
    )
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "CONFIG_SCHEMA_INVALID"

    rollback = client.post(
        "/api/v1/admin/config/gameplay/rollback",
        json={"operator_id": "admin_local", "target_version": "v1"},
    )
    assert rollback.status_code == 200
    assert rollback.json()["data"]["version"] == "v1"


def test_task_2_5_state_machine_reads_configured_transitions() -> None:
    from services.api.app.core.errors import BusinessError
    from services.api.app.modules.session.service import ChallengeStateService

    service = ChallengeStateService()
    assert service.transition("NOT_STARTED", "GUIDE_LEVEL", {}) == "GUIDE_LEVEL"

    with pytest.raises(BusinessError) as exc:
        service.transition("NOT_STARTED", "SUCCESS", {})

    assert exc.value.code == "INVALID_STATE_TRANSITION"


def test_task_2_6_level_draft_crud_preserves_tile_physical_fields(client: TestClient) -> None:
    draft_payload = {
        "title": "daily level draft",
        "rule_profile_id": "rule_default_v1",
        "tiles": [
            {
                "tile_id": "tile_001",
                "layer": 2,
                "x": 128.5,
                "y": 256.5,
                "type": "bamboo_1",
                "slot_hash": "slot_hash_001",
                "z_index": 20,
                "rotation": 0,
                "group_key": "group_a",
            }
        ],
    }

    created = client.post("/api/v1/admin/levels/drafts", json=draft_payload)
    assert created.status_code == 200
    draft_id = created.json()["data"]["draft_id"]

    loaded = client.get(f"/api/v1/admin/levels/drafts/{draft_id}")
    assert loaded.status_code == 200
    tile = loaded.json()["data"]["tiles"][0]
    for field_name in ("tile_id", "layer", "x", "y", "type", "slot_hash"):
        assert tile[field_name] == draft_payload["tiles"][0][field_name]

    updated = client.put(
        f"/api/v1/admin/levels/drafts/{draft_id}",
        json={**draft_payload, "title": "updated draft"},
    )
    assert updated.status_code == 200
    assert updated.json()["data"]["title"] == "updated draft"
