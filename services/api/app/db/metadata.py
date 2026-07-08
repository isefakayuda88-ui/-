from sqlmodel import SQLModel

from services.api.app.modules.admin.models import AuditLog
from services.api.app.modules.auth.models import AuthIdentity, ProvinceAttribution, UserProfile
from services.api.app.modules.config.models import (
    ConfigBundle,
    ConfigPublishRecord,
    ConfigSchema,
    RuleProfile,
    StateTransition,
)
from services.api.app.modules.event.models import EventLog
from services.api.app.modules.leaderboard.models import LeaderboardScore
from services.api.app.modules.level.models import (
    LevelConfig,
    LevelPublishApproval,
    LevelRolloutPolicy,
    LevelSolverReport,
    LevelTile,
)
from services.api.app.modules.prop_ad.models import AdPolicy, PityPolicy, PropPolicy, RewardGrant
from services.api.app.modules.replay.models import ReplayJob
from services.api.app.modules.risk.models import GhostLimitRecord, RiskCase, RiskPolicy
from services.api.app.modules.session.models import (
    GameSession,
    IdempotencyKey,
    MoveLogArchive,
    VerifyResult,
)

metadata = SQLModel.metadata

__all__ = [
    "AdPolicy",
    "AuditLog",
    "AuthIdentity",
    "ConfigBundle",
    "ConfigPublishRecord",
    "ConfigSchema",
    "EventLog",
    "GameSession",
    "GhostLimitRecord",
    "IdempotencyKey",
    "LeaderboardScore",
    "LevelConfig",
    "LevelPublishApproval",
    "LevelRolloutPolicy",
    "LevelSolverReport",
    "LevelTile",
    "MoveLogArchive",
    "PityPolicy",
    "PropPolicy",
    "ProvinceAttribution",
    "ReplayJob",
    "RewardGrant",
    "RiskCase",
    "RiskPolicy",
    "RuleProfile",
    "StateTransition",
    "UserProfile",
    "VerifyResult",
    "metadata",
]
