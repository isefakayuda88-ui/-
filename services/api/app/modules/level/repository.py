import json
from copy import deepcopy
from hashlib import sha256

from services.api.app.db.types import JsonDict, new_id, utc_now
from services.api.app.modules.level.schemas import LevelDraftPayload

LEVEL_DRAFTS: dict[str, JsonDict] = {}
SOLVER_TASKS: dict[str, JsonDict] = {}
SOLVER_REPORTS: dict[str, JsonDict] = {}
PUBLISHED_LEVELS: dict[str, dict[str, JsonDict]] = {}
ROLLOUT_POLICIES: dict[str, JsonDict] = {}


class LevelRepository:
    def create_draft(self, payload: LevelDraftPayload) -> JsonDict:
        draft_id = new_id()
        draft = {
            "draft_id": draft_id,
            "title": payload.title,
            "rule_profile_id": payload.rule_profile_id,
            "tiles": [tile.model_dump() for tile in payload.tiles],
            "status": "draft",
            "created_at": utc_now().isoformat(),
            "updated_at": utc_now().isoformat(),
        }
        LEVEL_DRAFTS[draft_id] = draft
        return deepcopy(draft)

    def get_draft(self, draft_id: str) -> JsonDict | None:
        draft = LEVEL_DRAFTS.get(draft_id)
        return deepcopy(draft) if draft else None

    def update_draft(self, draft_id: str, payload: LevelDraftPayload) -> JsonDict | None:
        draft = LEVEL_DRAFTS.get(draft_id)
        if draft is None:
            return None

        draft.update(
            {
                "title": payload.title,
                "rule_profile_id": payload.rule_profile_id,
                "tiles": [tile.model_dump() for tile in payload.tiles],
                "updated_at": utc_now().isoformat(),
            }
        )
        return deepcopy(draft)

    def create_solver_task(self, draft_id: str) -> JsonDict:
        task_id = new_id()
        task = {
            "task_id": task_id,
            "draft_id": draft_id,
            "status": "queued",
            "created_at": utc_now().isoformat(),
            "updated_at": utc_now().isoformat(),
        }
        SOLVER_TASKS[task_id] = task
        return deepcopy(task)

    def get_solver_task(self, task_id: str) -> JsonDict | None:
        task = SOLVER_TASKS.get(task_id)
        return deepcopy(task) if task else None

    def update_solver_task(self, task_id: str, **updates: object) -> JsonDict | None:
        task = SOLVER_TASKS.get(task_id)
        if task is None:
            return None
        task.update(updates)
        task["updated_at"] = utc_now().isoformat()
        return deepcopy(task)

    def save_solver_report(self, task_id: str, report: JsonDict) -> JsonDict:
        SOLVER_REPORTS[task_id] = deepcopy(report)
        return deepcopy(report)

    def get_solver_report(self, task_id: str) -> JsonDict | None:
        report = SOLVER_REPORTS.get(task_id)
        return deepcopy(report) if report else None

    def latest_solver_report_for_draft(self, draft_id: str) -> JsonDict | None:
        for task_id, task in reversed(SOLVER_TASKS.items()):
            if task["draft_id"] == draft_id:
                report = SOLVER_REPORTS.get(task_id)
                if report:
                    return deepcopy(report)
        return None

    def next_level_version(self, level_id: str) -> str:
        current_versions = PUBLISHED_LEVELS.get(level_id, {})
        return f"v{len(current_versions) + 1}"

    def publish_level(self, level: JsonDict) -> JsonDict:
        level_id = str(level["level_id"])
        level_version = str(level["level_version"])
        PUBLISHED_LEVELS.setdefault(level_id, {})[level_version] = deepcopy(level)
        return deepcopy(level)

    def get_published_level(self, level_id: str, level_version: str) -> JsonDict | None:
        level = PUBLISHED_LEVELS.get(level_id, {}).get(level_version)
        return deepcopy(level) if level else None

    def set_rollout_policy(self, policy: JsonDict) -> JsonDict:
        ROLLOUT_POLICIES.pop(str(policy["level_id"]), None)
        ROLLOUT_POLICIES[str(policy["level_id"])] = deepcopy(policy)
        return deepcopy(policy)

    def get_rollout_policy(self, level_id: str) -> JsonDict | None:
        policy = ROLLOUT_POLICIES.get(level_id)
        return deepcopy(policy) if policy else None

    def first_active_rollout(self) -> JsonDict | None:
        for policy in reversed(ROLLOUT_POLICIES.values()):
            if policy.get("status") == "active":
                return deepcopy(policy)
        return None


def checksum_level(payload: JsonDict) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(raw.encode()).hexdigest()
