from typing import Any


def seed_rule_profile() -> dict[str, Any]:
    return {
        "rule_profile_id": "rule_default_v1",
        "name": "default_daily_rule",
        "version": "v1",
        "slot_capacity": 7,
        "match_count": 3,
        "cover_threshold": 0.45,
        "fail_policy": {
            "slot_full": "DYING",
            "verify_failed": "REVIEW_FAILED",
        },
        "revive_policy_id": "revive_default_v1",
        "status": "active",
    }


def seed_state_transition() -> list[dict[str, Any]]:
    return [
        {"from_state": "NOT_STARTED", "to_state": "GUIDE_LEVEL", "guard_config": {}},
        {"from_state": "GUIDE_LEVEL", "to_state": "CHALLENGING", "guard_config": {}},
        {"from_state": "CHALLENGING", "to_state": "DYING", "guard_config": {"slot_full": True}},
        {"from_state": "DYING", "to_state": "CHALLENGING", "guard_config": {"revived": True}},
        {"from_state": "CHALLENGING", "to_state": "VERIFYING", "guard_config": {"cleared": True}},
        {"from_state": "VERIFYING", "to_state": "SUCCESS", "guard_config": {"verified": True}},
        {"from_state": "VERIFYING", "to_state": "FAILED", "guard_config": {"verified": False}},
        {
            "from_state": "FAILED",
            "to_state": "REVIEW_FAILED",
            "guard_config": {"risk_review_required": True},
        },
    ]


def seed_prop_policy() -> dict[str, Any]:
    return {
        "prop_policy_id": "prop_default_remove_three_v1",
        "user_segment": "all",
        "level_type": "daily",
        "prop_type": "remove_three",
        "free_quota": 1,
        "daily_cap": 3,
        "session_cap": 1,
        "ad_required": True,
        "config_json": {"requires_available_tiles": True},
        "status": "active",
        "version": "v1",
    }


def seed_ad_policy() -> dict[str, Any]:
    return {
        "ad_policy_id": "ad_default_rewarded_v1",
        "user_segment": "all",
        "level_type": "daily",
        "ad_unit": "rewarded_prop",
        "daily_cap": 8,
        "session_cap": 3,
        "reward_config": {"grant": "prop_quota"},
        "frequency_config": {"cooldown_seconds": 30},
        "status": "active",
        "version": "v1",
    }


def seed_risk_policy() -> dict[str, Any]:
    return {
        "risk_policy_id": "risk_default_v1",
        "policy_key": "base_replay_risk",
        "threshold_json": {
            "min_click_interval_ms": 80,
            "max_invalid_clicks": 3,
            "max_replay_drift": 0,
        },
        "action_json": {"high_risk": "ghost_limit"},
        "status": "active",
        "version": "v1",
    }


def seed_all_config() -> dict[str, Any]:
    return {
        "rule_profile": seed_rule_profile(),
        "state_transition": seed_state_transition(),
        "prop_policy": seed_prop_policy(),
        "ad_policy": seed_ad_policy(),
        "risk_policy": seed_risk_policy(),
    }
