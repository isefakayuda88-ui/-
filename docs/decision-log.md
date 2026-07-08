# Decision Log

| Key                             | Decision Needed                                                     | Current Value | config_placeholder                                  | Owner              | Status |
| ------------------------------- | ------------------------------------------------------------------- | ------------- | --------------------------------------------------- | ------------------ | ------ |
| `second_level_target_pass_rate` | Target pass rate for level 2 difficulty tuning.                     | TBD           | `gameplay.difficulty.second_level_target_pass_rate` | Product            | TBD    |
| `daily_ad_cap`                  | Daily rewarded-ad upper bound per user.                             | TBD           | `ads.frequency.daily_ad_cap`                        | Product/Ops        | TBD    |
| `prop_free_quota`               | Free quota for each prop per session/day.                           | TBD           | `props.quota.free_quota_by_prop`                    | Product/Ops        | TBD    |
| `province_source_priority`      | Priority order for location, IP, user choice, and ops override.     | TBD           | `ranking.province.source_priority`                  | Product/Compliance | TBD    |
| `ghost_limit_policy`            | Conditions and duration for hidden leaderboard throttling.          | TBD           | `risk.ghost_limit.policy`                           | Risk/Ops           | TBD    |
| `paid_acquisition_enabled`      | Whether MVP includes paid acquisition traffic.                      | TBD           | `growth.paid_acquisition.enabled`                   | Growth             | TBD    |
| `level_editor_delivery`         | Whether the first editor ships as internal admin UI or file import. | TBD           | `admin.level_editor.delivery_mode`                  | Product/Tech       | TBD    |
| `phase2_direction`              | Next major direction after MVP validation.                          | TBD           | `product.phase2.direction`                          | Product            | TBD    |

Unconfirmed items must remain configurable and cannot be encoded as constants
in front-end components, backend services, workers, or migrations.
