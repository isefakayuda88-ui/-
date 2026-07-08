import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(relative_path: str) -> dict[str, object]:
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def test_task_3_1_and_3_2_frontend_apps_are_real_vite_workspaces() -> None:
    admin_package = read_json("apps/admin/package.json")
    game_package = read_json("apps/game/package.json")

    assert admin_package["name"] == "@mahjong/admin"
    assert game_package["name"] == "@mahjong/game"
    assert {"vue", "element-plus", "pinia"} <= set(admin_package["dependencies"])
    assert "vite" in admin_package["devDependencies"]
    assert "vite" in game_package["devDependencies"]
    assert (ROOT / "apps/admin/src/main.ts").exists()
    assert (ROOT / "apps/game/src/main.ts").exists()


def test_task_3_3_api_client_uses_generated_contracts() -> None:
    api_client = (ROOT / "packages/contracts/src/apiClient.ts").read_text(encoding="utf-8")
    index = (ROOT / "packages/contracts/src/index.ts").read_text(encoding="utf-8")

    assert "LevelConfigDTO" in api_client
    assert "MoveLogDTO" in api_client
    assert "createApiClient" in api_client
    assert "export * from './generated'" in index


def test_task_3_4_to_3_21_game_modules_exist_and_preserve_replay_fields() -> None:
    required_paths = (
        "apps/game/src/state/gameStore.ts",
        "apps/game/src/level/levelCache.ts",
        "apps/game/src/assets/skinLoader.ts",
        "apps/game/src/rendering/canvasRenderer.ts",
        "apps/game/src/rules/coverDetector.ts",
        "apps/game/src/input/clickQueue.ts",
        "apps/game/src/slot/slotController.ts",
        "apps/game/src/animation/scheduler.ts",
        "apps/game/src/ui/modalController.ts",
        "apps/game/src/telemetry/moveRecorder.ts",
        "apps/game/src/network/completionReporter.ts",
        "apps/game/src/props/propPanel.ts",
        "apps/game/src/ads/rewardedAdAdapter.ts",
        "apps/game/src/leaderboard/leaderboardClient.ts",
        "apps/game/src/openData/openDataAdapter.ts",
        "apps/game/src/share/reportCard.ts",
        "apps/game/src/analytics/events.ts",
    )

    for relative_path in required_paths:
        assert (ROOT / relative_path).exists(), f"missing {relative_path}"

    move_recorder = (ROOT / "apps/game/src/telemetry/moveRecorder.ts").read_text(encoding="utf-8")
    for field_name in ("tile_id", "layer", "x", "y", "type", "slot_hash"):
        assert field_name in move_recorder


def test_task_3_22_to_3_32_admin_views_cover_expected_workflows() -> None:
    required_paths = (
        "apps/admin/src/App.vue",
        "apps/admin/src/stores/adminShell.ts",
        "apps/admin/src/pages/LevelEditorPage.vue",
        "apps/admin/src/components/CanvasBoard.vue",
        "apps/admin/src/components/TilePalette.vue",
        "apps/admin/src/components/LayerPanel.vue",
        "apps/admin/src/components/SolverPanel.vue",
        "apps/admin/src/components/PublishDrawer.vue",
        "apps/admin/src/components/SchemaForm.vue",
        "apps/admin/src/components/RiskAuditTable.vue",
        "apps/admin/src/pages/DataDashboardPage.vue",
    )

    for relative_path in required_paths:
        assert (ROOT / relative_path).exists(), f"missing {relative_path}"

    app_vue = (ROOT / "apps/admin/src/App.vue").read_text(encoding="utf-8")
    assert "运营后台" in app_vue
    assert "风控审计" in app_vue
    assert "配置中心" in app_vue
