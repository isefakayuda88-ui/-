import json
from pathlib import Path

from fastapi.testclient import TestClient

from scripts.performance_smoke import run_performance_smoke
from services.api.app.main import create_app
from tests.test_phase2_level_pipeline import create_draft, valid_draft_payload
from tests.test_phase2_ops_services import completion_moves
from tests.test_phase2_replay_rules import publish_active_level

ROOT = Path(__file__).resolve().parents[1]


def test_task_4_1_golden_fixtures_preserve_replay_fields() -> None:
    fixture = json.loads(
        (ROOT / "packages/rule-fixtures/golden/level_valid.json").read_text(encoding="utf-8")
    )

    assert fixture["tiles"]
    for tile in fixture["tiles"]:
        assert {"tile_id", "layer", "x", "y", "type", "slot_hash"} <= set(tile)


def test_task_4_2_database_migration_contains_core_tables() -> None:
    from services.api.app.db.metadata import metadata

    assert {"config_bundle", "level_tile", "game_session", "leaderboard_score"} <= set(
        metadata.tables
    )


def test_task_4_3_to_4_4_config_and_level_validation_negative_paths() -> None:
    client = TestClient(create_app())
    invalid_config = client.post(
        "/api/v1/admin/config/gameplay/publish",
        json={
            "operator_id": "admin",
            "version": "bad_config",
            "schema_json": {
                "type": "object",
                "required": ["slot_capacity"],
                "properties": {"slot_capacity": {"type": "integer"}},
            },
            "value_json": {"slot_capacity": "seven"},
            "gray_rule": {},
        },
    )
    assert invalid_config.status_code == 422

    draft_id = create_draft(client)
    invalid_level = valid_draft_payload()
    invalid_level["tiles"] = invalid_level["tiles"][:2]  # type: ignore[index]
    updated = client.put(f"/api/v1/admin/levels/drafts/{draft_id}", json=invalid_level)
    assert updated.status_code == 200
    validation = client.post(f"/api/v1/admin/levels/drafts/{draft_id}/validate")
    assert validation.status_code == 422


def test_task_4_5_and_4_6_rule_engine_python_and_typescript_tests_exist() -> None:
    assert (ROOT / "services/api/app/game_rules/engine.py").exists()
    assert (ROOT / "apps/game/src/gameModules.test.ts").exists()


def test_task_4_7_to_4_10_replay_consistency_security_and_idempotency() -> None:
    from services.api.app.modules.replay.service import ReplayVerifier

    client = TestClient(create_app())
    level = publish_active_level(client)
    session_id, moves = completion_moves(client)
    payload = {"request_id": "phase4_replay_001", "moves": moves}

    first = client.post(f"/api/v1/game/sessions/{session_id}/move-log", json=payload)
    second = client.post(f"/api/v1/game/sessions/{session_id}/move-log", json=payload)
    assert first.status_code == 200
    assert second.json()["data"] == first.json()["data"]

    bad_move = [{**moves[0], "tile_id": "not_in_level"}]
    invalid = ReplayVerifier().verify(session_id, bad_move)
    assert invalid["verified"] is False
    assert invalid["failure_code"] == "ILLEGAL_TILE"
    assert level["tiles"][0]["tile_id"] == moves[0]["tile_id"]


def test_task_4_11_to_4_14_ad_leaderboard_ghost_and_event_regressions() -> None:
    from services.api.app.modules.leaderboard.service import LeaderboardService
    from services.api.app.modules.prop_ad.service import RewardGrantService
    from services.api.app.modules.risk.service import GhostLimitService

    first = RewardGrantService().handle_callback("phase4_ad", "user", "session", "rewarded", True)
    duplicate = RewardGrantService().handle_callback(
        "phase4_ad",
        "user",
        "session",
        "rewarded",
        True,
    )
    assert duplicate == first

    GhostLimitService().apply("phase4_ghost", "risk")
    leaderboard = LeaderboardService()
    leaderboard.write_score("phase4_ghost", "s1", 100, 1000, True, "Guangdong", "today")
    leaderboard.write_score("phase4_rank", "s2", 200, 1000, True, "Guangdong", "today")
    public = leaderboard.query_public("today")
    assert all(item["verified"] and not item["ghosted"] for item in public["items"])

    client = TestClient(create_app())
    rejected = client.post(
        "/api/v1/events/batch",
        json={"events": [{"event_name": "not_allowed", "event_payload": {}}]},
    )
    assert rejected.status_code == 422


def test_task_4_15_to_4_18_frontend_test_and_e2e_entrypoints_exist() -> None:
    assert (ROOT / "apps/admin/src/adminModules.test.ts").exists()
    assert (ROOT / "apps/game/src/gameModules.test.ts").exists()
    assert (ROOT / "apps/game/src/network/completionReporter.ts").exists()
    assert (ROOT / "apps/game/src/level/levelCache.ts").exists()


def test_task_4_19_to_4_22_performance_midnight_security_and_compliance() -> None:
    from services.worker.daily_jobs import daily_level_activation_job, leaderboard_snapshot_job

    perf = run_performance_smoke(100)
    assert perf["status"] == "passed"
    assert perf["elapsed_ms"] < 1000

    assert daily_level_activation_job("2026-07-08")["status"] == "succeeded"
    assert leaderboard_snapshot_job("2026-07-08")["status"] == "succeeded"

    client = TestClient(create_app())
    error = client.get("/api/v1/config/bundle", params={"namespace": "missing"}).json()
    assert "Traceback" not in json.dumps(error)

    compliance = (ROOT / "docs/compliance/share-copy.md").read_text(encoding="utf-8")
    assert "分享后领取奖励" in compliance
    assert "今日成绩已生成" in compliance


def test_task_4_23_to_4_24_release_checklist_and_monitoring_plan_exist() -> None:
    checklist = ROOT / "docs/release/checklist.md"
    monitoring = ROOT / "docs/release/monitoring-72h.md"

    assert checklist.exists()
    assert monitoring.exists()
    assert "上线准入" in checklist.read_text(encoding="utf-8")
    assert "72 小时" in monitoring.read_text(encoding="utf-8")
