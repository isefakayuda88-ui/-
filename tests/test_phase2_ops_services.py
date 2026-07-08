from fastapi.testclient import TestClient

from services.api.app.main import create_app
from tests.test_phase2_replay_rules import publish_active_level


def completion_moves(client: TestClient) -> tuple[str, list[dict[str, object]]]:
    level = publish_active_level(client)
    session = client.post("/api/v1/game/sessions", json={"user_id": "ops_user"}).json()["data"]
    moves = [
        {
            "move_id": f"move_{index}",
            "session_id": session["session_id"],
            "action": "click",
            "client_seq": index,
            "tile_id": tile["tile_id"],
            "layer": tile["layer"],
            "x": tile["x"],
            "y": tile["y"],
            "type": tile["type"],
            "slot_hash": tile["slot_hash"],
            "created_at_ms": index * 1000,
            "payload": {},
        }
        for index, tile in enumerate(level["tiles"], start=1)
    ]
    return str(session["session_id"]), moves


def test_task_2_21_verify_pipeline_writes_passed_result() -> None:
    from services.worker.verify_result_worker import process_verify_task

    client = TestClient(create_app())
    session_id, moves = completion_moves(client)

    submitted = client.post(
        f"/api/v1/game/sessions/{session_id}/completion",
        json={"request_id": "complete_001", "moves": moves},
    )
    assert submitted.status_code == 200
    data = submitted.json()["data"]
    assert data["status"] == "VERIFYING"

    result = process_verify_task(data["task_id"])
    assert result["verified"] is True
    assert result["status"] == "SUCCESS"


def test_task_2_22_to_2_23_prop_ad_quota_and_reward_callback_are_idempotent() -> None:
    from services.api.app.modules.prop_ad.service import AdQuotaService, PropQuotaService

    prop_quota = PropQuotaService()
    first = prop_quota.consume("quota_user", "session_a", "remove_three")
    second = prop_quota.consume("quota_user", "session_a", "remove_three")
    assert first["allowed"] is True
    assert second["allowed"] is False

    ad_quota = AdQuotaService()
    assert ad_quota.consume("quota_user", "2026-07-08", "rewarded_prop")["allowed"] is True

    client = TestClient(create_app())
    payload = {
        "request_id": "ad_reward_001",
        "user_id": "quota_user",
        "session_id": "session_a",
        "ad_unit": "rewarded_prop",
        "completed": True,
    }
    first_callback = client.post("/api/v1/ad/wechat/reward-callback", json=payload)
    duplicate_callback = client.post("/api/v1/ad/wechat/reward-callback", json=payload)
    assert first_callback.status_code == 200
    assert duplicate_callback.json()["data"] == first_callback.json()["data"]


def test_task_2_24_to_2_28_leaderboard_province_risk_and_ghosting() -> None:
    from services.api.app.modules.auth.service import ProvinceAttributionService
    from services.api.app.modules.leaderboard.service import LeaderboardService
    from services.api.app.modules.risk.service import GhostLimitService, RiskService

    province = ProvinceAttributionService().upsert(
        user_id="rank_user",
        province="Guangdong",
        province_source="user_choice",
        source_confidence=0.9,
    )
    assert province["province_source"] == "user_choice"

    risk = RiskService().evaluate(
        user_id="rank_user",
        signals={"min_click_interval_ms": 20, "invalid_clicks": 4, "duplicate_submit": True},
    )
    assert risk["risk_score"] > 0

    GhostLimitService().apply("ghost_user", "script_pattern")
    leaderboard = LeaderboardService()
    assert leaderboard.write_score(
        user_id="ghost_user",
        session_id="ghost_session",
        score=100,
        elapsed_ms=5000,
        verified=True,
        province="Guangdong",
        board_type="today",
    )["ghosted"] is True
    assert leaderboard.write_score(
        user_id="rank_user",
        session_id="rank_session",
        score=200,
        elapsed_ms=4000,
        verified=True,
        province=province["province"],
        board_type="today",
    )["ranked"] is True

    client = TestClient(create_app())
    public_board = client.get("/api/v1/leaderboards/today").json()["data"]
    assert all(item["verified"] and not item["ghosted"] for item in public_board["items"])
    assert any(item["user_id"] == "rank_user" for item in public_board["items"])
    assert all(item["user_id"] != "ghost_user" for item in public_board["items"])


def test_task_2_29_to_2_30_events_and_report_card() -> None:
    client = TestClient(create_app())
    accepted = client.post(
        "/api/v1/events/batch",
        json={
            "events": [
                {"event_name": "app_open", "event_payload": {"source": "test"}},
                {"event_name": "level_success", "event_payload": {"level_id": "daily"}},
            ]
        },
    )
    assert accepted.status_code == 200
    assert accepted.json()["data"]["accepted"] == 2

    rejected = client.post(
        "/api/v1/events/batch",
        json={"events": [{"event_name": "unknown_event", "event_payload": {}}]},
    )
    assert rejected.status_code == 422
    assert rejected.json()["error"]["code"] == "EVENT_NOT_ALLOWED"

    report = client.get("/api/v1/share/report-card", params={"user_id": "rank_user"})
    assert report.status_code == 200
    data = report.json()["data"]
    assert data["user_id"] == "rank_user"
    assert data["template_id"]
    assert "share" not in data["copy"].lower()
