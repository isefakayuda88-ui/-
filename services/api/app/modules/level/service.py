from collections import Counter
from datetime import date

from services.api.app.core.errors import BusinessError
from services.api.app.db.types import JsonDict
from services.api.app.modules.admin.repository import AdminRepository
from services.api.app.modules.level.repository import LevelRepository, checksum_level
from services.api.app.modules.level.schemas import (
    LevelDraftPayload,
    LevelPublishRequest,
    LevelRollbackRequest,
    LevelRolloutRequest,
)
from services.api.app.seeds.default_config import seed_rule_profile


class LevelService:
    def __init__(self) -> None:
        self._repository = LevelRepository()

    def create_draft(self, payload: LevelDraftPayload) -> JsonDict:
        return self._repository.create_draft(payload)

    def get_draft(self, draft_id: str) -> JsonDict:
        draft = self._repository.get_draft(draft_id)
        if draft is None:
            raise BusinessError(
                code="LEVEL_DRAFT_NOT_FOUND",
                message=f"Level draft not found: {draft_id}",
                status_code=404,
            )
        return draft

    def update_draft(self, draft_id: str, payload: LevelDraftPayload) -> JsonDict:
        draft = self._repository.update_draft(draft_id, payload)
        if draft is None:
            raise BusinessError(
                code="LEVEL_DRAFT_NOT_FOUND",
                message=f"Level draft not found: {draft_id}",
                status_code=404,
            )
        return draft


class LevelValidationService:
    canvas_width = 1080
    canvas_height = 1920
    severe_overlap_px = 8

    def validate_payload(self, payload: LevelDraftPayload) -> JsonDict:
        rule_profile = seed_rule_profile()
        match_count = int(rule_profile["match_count"])
        issues: list[str] = []
        tiles = [tile.model_dump() for tile in payload.tiles]

        if len(tiles) % match_count != 0:
            issues.append("tile_count_match_count")

        type_counts = Counter(tile["type"] for tile in tiles)
        if any(count % match_count != 0 for count in type_counts.values()):
            issues.append("type_count_match_count")

        if len({tile["tile_id"] for tile in tiles}) != len(tiles):
            issues.append("duplicate_tile_id")

        for tile in tiles:
            if not (0 <= tile["x"] <= self.canvas_width and 0 <= tile["y"] <= self.canvas_height):
                issues.append("coordinate_bounds")
                break

        for index, tile in enumerate(tiles):
            for other in tiles[index + 1 :]:
                same_layer = tile["layer"] == other["layer"]
                overlap_x = abs(tile["x"] - other["x"]) < self.severe_overlap_px
                overlap_y = abs(tile["y"] - other["y"]) < self.severe_overlap_px
                if same_layer and overlap_x and overlap_y:
                    issues.append("same_layer_overlap")
                    break

        if issues:
            raise BusinessError(
                code="LEVEL_VALIDATION_FAILED",
                message="Level draft structure validation failed.",
                status_code=422,
                details={"issues": sorted(set(issues))},
            )

        return {"valid": True, "issues": []}

    def validate_draft(self, draft: JsonDict) -> JsonDict:
        return self.validate_payload(LevelDraftPayload(**draft))


class SolverTaskService:
    def __init__(self) -> None:
        self._repository = LevelRepository()

    def create_task(self, draft_id: str) -> JsonDict:
        if self._repository.get_draft(draft_id) is None:
            raise BusinessError(
                code="LEVEL_DRAFT_NOT_FOUND",
                message=f"Level draft not found: {draft_id}",
                status_code=404,
            )
        return self._repository.create_solver_task(draft_id)

    def get_task_events(self, task_id: str) -> str:
        task = self._repository.get_solver_task(task_id)
        if task is None:
            raise BusinessError(
                code="SOLVER_TASK_NOT_FOUND",
                message=f"Solver task not found: {task_id}",
                status_code=404,
            )

        report = self._repository.get_solver_report(task_id)
        event_name = str(task["status"])
        payload = report or task
        return f"event: {event_name}\ndata: {payload}\n\n"


class LevelPublishService:
    def __init__(self) -> None:
        self._repository = LevelRepository()
        self._validation = LevelValidationService()
        self._audit = AdminRepository()

    def publish(self, draft_id: str, payload: LevelPublishRequest) -> JsonDict:
        draft = self._repository.get_draft(draft_id)
        if draft is None:
            raise BusinessError(
                code="LEVEL_DRAFT_NOT_FOUND",
                message=f"Level draft not found: {draft_id}",
                status_code=404,
            )

        self._validation.validate_draft(draft)
        solver_report = self._repository.latest_solver_report_for_draft(draft_id)
        if not solver_report or not solver_report.get("solvable"):
            raise BusinessError(
                code="LEVEL_SOLVER_REPORT_REQUIRED",
                message="A passed solver report is required before publish.",
                status_code=409,
            )

        level_version = self._repository.next_level_version(payload.level_id)
        level = {
            "level_id": payload.level_id,
            "level_version": level_version,
            "title": draft["title"],
            "rule_profile_id": draft["rule_profile_id"],
            "tiles": draft["tiles"],
            "asset_manifest": {},
            "config_version": "v1",
            "status": "published",
            "published_at": date.today().isoformat(),
        }
        level["checksum"] = checksum_level(level)
        saved = self._repository.publish_level(level)
        self._audit.record_audit(
            operator_id=payload.operator_id,
            action="level_publish",
            resource_type="level_config",
            resource_id=f"{payload.level_id}:{level_version}",
            before_json={},
            after_json=saved,
        )
        return saved


class LevelRolloutService:
    def __init__(self) -> None:
        self._repository = LevelRepository()
        self._audit = AdminRepository()

    def rollout(self, level_id: str, payload: LevelRolloutRequest) -> JsonDict:
        level = self._repository.get_published_level(level_id, payload.active_version)
        if level is None:
            raise BusinessError(
                code="LEVEL_VERSION_NOT_FOUND",
                message=f"Level version not found: {level_id}:{payload.active_version}",
                status_code=404,
            )

        before = self._repository.get_rollout_policy(level_id) or {}
        policy = {
            "level_id": level_id,
            "active_version": payload.active_version,
            "gray_rule": payload.gray_rule,
            "status": "active",
            "updated_at": date.today().isoformat(),
        }
        saved = self._repository.set_rollout_policy(policy)
        self._audit.record_audit(
            operator_id=payload.operator_id,
            action="level_rollout",
            resource_type="level_rollout_policy",
            resource_id=level_id,
            before_json=before,
            after_json=saved,
        )
        return saved

    def rollback(self, level_id: str, payload: LevelRollbackRequest) -> JsonDict:
        rollout_payload = LevelRolloutRequest(
            operator_id=payload.operator_id,
            active_version=payload.target_version,
            gray_rule={"rollback": True},
        )
        return self.rollout(level_id, rollout_payload)


class TodayLevelService:
    def __init__(self) -> None:
        self._repository = LevelRepository()

    def get_today_level(self, target_date: str | None = None) -> JsonDict:
        today = date.today().isoformat()
        if target_date and target_date > today:
            raise BusinessError(
                code="FUTURE_LEVEL_NOT_AVAILABLE",
                message="Future level cannot be fetched before activation time.",
                status_code=403,
                details={"date": target_date, "today": today},
            )

        policy = self._repository.first_active_rollout()
        if policy is None:
            raise BusinessError(
                code="TODAY_LEVEL_NOT_READY",
                message="No active level rollout is available.",
                status_code=404,
            )

        level = self._repository.get_published_level(
            str(policy["level_id"]),
            str(policy["active_version"]),
        )
        if level is None:
            raise BusinessError(
                code="ACTIVE_LEVEL_VERSION_MISSING",
                message="Active rollout points to a missing level version.",
                status_code=500,
            )

        return {
            "level_config": level,
            "rule_profile": seed_rule_profile(),
            "config_version": level["config_version"],
            "asset_manifest": level["asset_manifest"],
        }
