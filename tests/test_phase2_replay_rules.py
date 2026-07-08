from datetime import UTC, datetime

from fastapi.testclient import TestClient

from services.api.app.main import create_app
from tests.test_phase2_level_pipeline import create_draft


def publish_active_level(client: TestClient) -> dict[str, object]:
    from services.worker.level_solver_worker import run_solver_task

    draft_id = create_draft(client)
    task = client.post(f"/api/v1/admin/levels/{draft_id}/solver-tasks").json()["data"]
    run_solver_task(task["task_id"])
    published = client.post(
        f"/api/v1/admin/levels/{draft_id}/publish",
        json={"operator_id": "admin_local", "level_id": "daily_replay"},
    ).json()["data"]
    client.post(
        "/api/v1/admin/levels/daily_replay/rollout",
        json={
            "operator_id": "admin_local",
            "active_version": published["level_version"],
            "gray_rule": {},
        },
    )
    return published


def test_task_2_14_session_creation_returns_signed_session() -> None:
    client = TestClient(create_app())
    level = publish_active_level(client)

    response = client.post("/api/v1/game/sessions", json={"user_id": "user_local"})

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["session_id"]
    assert data["level_version"] == level["level_version"]
    assert data["seed"]
    assert data["expires_at"] > datetime.now(UTC).isoformat()
    assert data["token_sig"]


def test_task_2_15_to_2_18_rule_engine_cover_slot_and_props() -> None:
    from services.api.app.game_rules.cover import CoverDetector
    from services.api.app.game_rules.models import GameSnapshot, SlotState, TileState
    from services.api.app.game_rules.props import apply_remove_three, apply_undo
    from services.api.app.game_rules.slot import SlotBuffer

    low = TileState(tile_id="low", type="bamboo_1", x=0, y=0, layer=0, z_index=0)
    high = TileState(tile_id="high", type="bamboo_2", x=0, y=0, layer=1, z_index=1)
    assert CoverDetector.can_click(low, [low, high], cover_threshold=0.2) is False
    assert CoverDetector.can_click(high, [low, high], cover_threshold=0.2) is True

    slot = SlotBuffer(SlotState(capacity=7, match_count=3))
    tiles = [
        TileState(
            tile_id=f"match_{index}",
            type="bamboo_1",
            x=index * 80,
            y=0,
            layer=0,
            z_index=index,
        )
        for index in range(3)
    ]
    for tile in tiles:
        slot.apply_click(tile)
    assert slot.state.tiles == []
    assert {tile.tile_id for tile in slot.state.eliminated_tiles} == {
        "match_0",
        "match_1",
        "match_2",
    }

    snapshot = GameSnapshot(board=tiles, slot=SlotState(capacity=7, match_count=3))
    removed = apply_remove_three(snapshot, "bamboo_1")
    assert len(removed.board) == 0
    restored = apply_undo(removed)
    assert len(restored.board) == 3


def test_task_2_19_to_2_20_move_log_upload_idempotency_and_replay_verification() -> None:
    from services.api.app.modules.replay.service import ReplayVerifier

    client = TestClient(create_app())
    level = publish_active_level(client)
    session = client.post("/api/v1/game/sessions", json={"user_id": "user_replay"}).json()["data"]

    moves = []
    for sequence, tile in enumerate(level["tiles"], start=1):
        moves.append(
            {
                "move_id": f"move_{sequence}",
                "session_id": session["session_id"],
                "action": "click",
                "client_seq": sequence,
                "tile_id": tile["tile_id"],
                "layer": tile["layer"],
                "x": tile["x"],
                "y": tile["y"],
                "type": tile["type"],
                "slot_hash": tile["slot_hash"],
                "created_at_ms": sequence * 1000,
                "payload": {},
            }
        )

    payload = {"request_id": "request_replay_001", "moves": moves}
    uploaded = client.post(
        f"/api/v1/game/sessions/{session['session_id']}/move-log",
        json=payload,
    )
    duplicate = client.post(
        f"/api/v1/game/sessions/{session['session_id']}/move-log",
        json=payload,
    )

    assert uploaded.status_code == 200
    assert uploaded.json()["data"]["verified"] is True
    assert duplicate.json()["data"] == uploaded.json()["data"]

    invalid = ReplayVerifier().verify(
        session["session_id"],
        [{**moves[0], "tile_id": "missing_tile"}],
    )
    assert invalid["verified"] is False
    assert invalid["failure_code"] == "ILLEGAL_TILE"
