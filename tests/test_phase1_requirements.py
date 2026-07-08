from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_task_1_2_decision_documents_cover_required_open_items() -> None:
    adr = ROOT / "docs" / "adr" / "0001-mvp-architecture.md"
    decision_log = ROOT / "docs" / "decision-log.md"

    assert adr.exists()
    assert decision_log.exists()

    text = f"{adr.read_text(encoding='utf-8')}\n{decision_log.read_text(encoding='utf-8')}"
    required_decisions = (
        "second_level_target_pass_rate",
        "daily_ad_cap",
        "prop_free_quota",
        "province_source_priority",
        "ghost_limit_policy",
        "paid_acquisition_enabled",
        "level_editor_delivery",
        "phase2_direction",
    )

    for key in required_decisions:
        assert key in text

    assert "config_placeholder" in text
    assert "TBD" in text


def test_task_1_3_fastapi_modules_keep_thin_router_layout() -> None:
    modules_root = ROOT / "services" / "api" / "app" / "modules"
    module_names = (
        "auth",
        "config",
        "level",
        "session",
        "replay",
        "prop_ad",
        "leaderboard",
        "risk",
        "event",
        "admin",
    )
    required_files = ("router.py", "models.py", "schemas.py", "service.py", "repository.py")

    for module_name in module_names:
        module_root = modules_root / module_name
        assert module_root.exists(), f"missing module: {module_name}"
        for filename in required_files:
            assert (module_root / filename).exists(), f"missing {module_name}/{filename}"

    main_py = (ROOT / "services" / "api" / "app" / "main.py").read_text(encoding="utf-8")
    assert "register_module_routers" in main_py
    assert "SQLModel(" not in main_py


def test_task_1_4_infra_and_migration_entrypoints_exist() -> None:
    required_paths = (
        "docker-compose.yml",
        "alembic.ini",
        "services/api/alembic/env.py",
        "services/api/alembic/versions/0001_initial_schema.py",
        "services/api/app/core/health.py",
    )

    for relative_path in required_paths:
        assert (ROOT / relative_path).exists(), f"missing {relative_path}"

    compose_text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    for service_name in ("postgres", "redis", "minio"):
        assert service_name in compose_text


def test_task_1_5_to_1_12_table_columns_preserve_required_domain_fields() -> None:
    from services.api.app.db.metadata import metadata

    expected_columns = {
        "user_profile": {"user_id", "province", "created_at", "updated_at"},
        "auth_identity": {"identity_id", "user_id", "provider", "provider_subject"},
        "province_attribution": {
            "province",
            "province_source",
            "source_confidence",
            "updated_at",
        },
        "config_bundle": {
            "namespace",
            "schema_json",
            "value_json",
            "version",
            "status",
            "gray_rule",
            "effective_at",
            "rollback_from",
        },
        "rule_profile": {
            "slot_capacity",
            "match_count",
            "cover_threshold",
            "fail_policy",
            "revive_policy_id",
        },
        "state_transition": {"from_state", "to_state", "guard_config", "effect_config"},
        "prop_policy": {
            "user_segment",
            "level_type",
            "prop_type",
            "daily_cap",
            "session_cap",
        },
        "ad_policy": {"user_segment", "level_type", "ad_unit", "daily_cap", "session_cap"},
        "pity_policy": {"user_segment", "level_type", "trigger_rule", "grant_config"},
        "reward_grant": {"request_id", "user_id", "session_id", "status"},
        "level_config": {"level_id", "level_version", "checksum", "status"},
        "level_tile": {
            "tile_id",
            "tile_type",
            "x",
            "y",
            "layer",
            "z_index",
            "rotation",
            "group_key",
            "slot_hash",
        },
        "level_rollout_policy": {"level_id", "active_version", "gray_rule", "status"},
        "level_solver_report": {
            "solvable",
            "deadlock_rate",
            "avg_steps",
            "slot_peak",
            "prop_dependency",
        },
        "level_publish_approval": {"draft_id", "approver_user_id", "status"},
        "audit_log": {"operator_id", "action", "resource_type", "before_json", "after_json"},
        "game_session": {
            "session_id",
            "user_id",
            "level_id",
            "level_version",
            "seed",
            "token_sig",
            "expires_at",
            "status",
        },
        "move_log_archive": {"session_id", "payload_uri", "payload_checksum", "slot_state_hash"},
        "verify_result": {"session_id", "verified", "failure_code", "replay_hash"},
        "idempotency_key": {"request_id", "scope", "expires_at"},
        "leaderboard_score": {"verified", "ghosted", "province", "board_type"},
        "event_log": {"event_name", "event_payload", "trace_id"},
        "risk_policy": {"policy_key", "threshold_json", "status"},
        "risk_case": {"user_id", "risk_score", "reason_code", "status"},
        "ghost_limit_record": {"user_id", "reason_code", "active", "released_at"},
    }

    for table_name, columns in expected_columns.items():
        assert table_name in metadata.tables, f"missing table {table_name}"
        actual_columns = set(metadata.tables[table_name].columns.keys())
        assert columns <= actual_columns, f"{table_name} missing {columns - actual_columns}"


def test_task_1_13_redis_key_specs_define_ttl_or_lifecycle() -> None:
    from services.api.app.core.redis_keys import REDIS_KEY_SPECS

    required_patterns = {
        "today_level:{date}:{segment}",
        "rank:{date}:{board_type}",
        "ad_quota:{user_id}:{date}",
        "idempotency:{request_id}",
        "config:{namespace}:{version}",
    }
    actual_patterns = {spec.pattern for spec in REDIS_KEY_SPECS.values()}

    assert required_patterns <= actual_patterns
    for spec in REDIS_KEY_SPECS.values():
        assert spec.ttl_seconds is not None or spec.lifecycle


def test_task_1_14_external_ports_are_protocol_only() -> None:
    from services.api.app.core import ports

    for name in (
        "WechatAuthPort",
        "WechatAdPort",
        "OpenDataPort",
        "ObjectStoragePort",
        "QueuePort",
    ):
        protocol = getattr(ports, name)
        assert getattr(protocol, "_is_protocol", False), f"{name} must be a Protocol"


def test_task_1_15_contract_dtos_preserve_replay_fields() -> None:
    from services.api.app.contracts.dtos import (
        ConfigBundleDTO,
        LevelConfigDTO,
        LevelTileDTO,
        MoveLogDTO,
        RuleProfileDTO,
    )

    assert {"level_id", "level_version", "tiles"} <= set(LevelConfigDTO.model_fields)
    assert {"tile_id", "layer", "x", "y", "type", "slot_hash"} <= set(
        LevelTileDTO.model_fields
    )
    assert {"tile_id", "layer", "x", "y", "type", "slot_hash"} <= set(MoveLogDTO.model_fields)
    assert {"slot_capacity", "match_count", "cover_threshold"} <= set(RuleProfileDTO.model_fields)
    assert {"namespace", "schema_json", "value_json", "version"} <= set(
        ConfigBundleDTO.model_fields
    )

    generated_ts = ROOT / "packages" / "contracts" / "src" / "generated.ts"
    assert generated_ts.exists()
    assert "export interface LevelTileDTO" in generated_ts.read_text(encoding="utf-8")


def test_task_1_16_seed_config_keeps_game_rules_configurable() -> None:
    from services.api.app.seeds.default_config import (
        seed_ad_policy,
        seed_prop_policy,
        seed_risk_policy,
        seed_rule_profile,
        seed_state_transition,
    )

    rule_profile = seed_rule_profile()
    prop_policy = seed_prop_policy()
    ad_policy = seed_ad_policy()
    risk_policy = seed_risk_policy()
    transitions = seed_state_transition()

    assert rule_profile["slot_capacity"] == 7
    assert rule_profile["match_count"] == 3
    assert prop_policy["session_cap"] == 1
    assert ad_policy["daily_cap"] > 0
    assert risk_policy["threshold_json"]
    assert {"NOT_STARTED", "GUIDE_LEVEL", "CHALLENGING", "VERIFYING", "SUCCESS", "FAILED"} <= {
        item["from_state"] for item in transitions
    } | {item["to_state"] for item in transitions}
