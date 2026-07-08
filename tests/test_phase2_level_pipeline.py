from fastapi.testclient import TestClient

from services.api.app.main import create_app


def valid_draft_payload(title: str = "valid daily draft") -> dict[str, object]:
    return {
        "title": title,
        "rule_profile_id": "rule_default_v1",
        "tiles": [
            {
                "tile_id": "tile_001",
                "layer": 0,
                "x": 10,
                "y": 10,
                "type": "bamboo_1",
                "slot_hash": "slot_hash_001",
                "z_index": 1,
                "rotation": 0,
                "group_key": "group_a",
            },
            {
                "tile_id": "tile_002",
                "layer": 0,
                "x": 90,
                "y": 10,
                "type": "bamboo_1",
                "slot_hash": "slot_hash_002",
                "z_index": 2,
                "rotation": 0,
                "group_key": "group_a",
            },
            {
                "tile_id": "tile_003",
                "layer": 1,
                "x": 170,
                "y": 10,
                "type": "bamboo_1",
                "slot_hash": "slot_hash_003",
                "z_index": 3,
                "rotation": 0,
                "group_key": "group_a",
            },
        ],
    }


def create_draft(client: TestClient) -> str:
    response = client.post("/api/v1/admin/levels/drafts", json=valid_draft_payload())
    assert response.status_code == 200
    return str(response.json()["data"]["draft_id"])


def test_task_2_7_level_validation_rejects_invalid_structure() -> None:
    from services.api.app.core.errors import BusinessError
    from services.api.app.modules.level.schemas import LevelDraftPayload
    from services.api.app.modules.level.service import LevelValidationService

    service = LevelValidationService()
    valid_result = service.validate_payload(LevelDraftPayload(**valid_draft_payload()))
    assert valid_result["valid"] is True

    invalid_payload = valid_draft_payload()
    invalid_payload["tiles"] = invalid_payload["tiles"][:2]  # type: ignore[index]
    try:
        service.validate_payload(LevelDraftPayload(**invalid_payload))
    except BusinessError as exc:
        assert exc.code == "LEVEL_VALIDATION_FAILED"
        assert "tile_count_match_count" in exc.details["issues"]
    else:  # pragma: no cover - defensive assertion.
        raise AssertionError("invalid level should fail validation")


def test_task_2_8_to_2_10_solver_task_worker_and_sse() -> None:
    from services.worker.level_solver_worker import run_solver_task

    client = TestClient(create_app())
    draft_id = create_draft(client)

    created = client.post(f"/api/v1/admin/levels/{draft_id}/solver-tasks")
    assert created.status_code == 200
    task = created.json()["data"]
    assert task["status"] == "queued"
    assert task["task_id"]

    report = run_solver_task(task["task_id"])
    assert report["solvable"] is True
    assert {"deadlock_rate", "avg_steps", "slot_peak", "prop_dependency"} <= set(report)

    events = client.get(f"/api/v1/admin/solver-tasks/{task['task_id']}/events")
    assert events.status_code == 200
    assert "event: succeeded" in events.text
    assert "solvable" in events.text


def test_task_2_11_to_2_13_publish_rollout_and_today_level() -> None:
    from services.worker.level_solver_worker import run_solver_task

    client = TestClient(create_app())
    draft_id = create_draft(client)
    task = client.post(f"/api/v1/admin/levels/{draft_id}/solver-tasks").json()["data"]
    run_solver_task(task["task_id"])

    published = client.post(
        f"/api/v1/admin/levels/{draft_id}/publish",
        json={"operator_id": "admin_local", "level_id": "daily_001"},
    )
    assert published.status_code == 200
    level = published.json()["data"]
    assert level["level_id"] == "daily_001"
    assert level["level_version"].startswith("v")
    assert level["checksum"]
    assert level["tiles"][0]["tile_id"] == "tile_001"
    assert level["tiles"][0]["slot_hash"] == "slot_hash_001"

    rolled_out = client.post(
        "/api/v1/admin/levels/daily_001/rollout",
        json={
            "operator_id": "admin_local",
            "active_version": level["level_version"],
            "gray_rule": {"percent": 50, "segments": ["local"]},
        },
    )
    assert rolled_out.status_code == 200
    assert rolled_out.json()["data"]["active_version"] == level["level_version"]

    today = client.get("/api/v1/game/today-level", params={"date": "2026-07-08"})
    assert today.status_code == 200
    data = today.json()["data"]
    assert data["level_config"]["level_id"] == "daily_001"
    assert data["rule_profile"]["slot_capacity"] == 7
    assert data["config_version"] == "v1"
    assert data["asset_manifest"] == {}

    rollback = client.post(
        "/api/v1/admin/levels/daily_001/rollback",
        json={"operator_id": "admin_local", "target_version": level["level_version"]},
    )
    assert rollback.status_code == 200
    assert rollback.json()["data"]["active_version"] == level["level_version"]
