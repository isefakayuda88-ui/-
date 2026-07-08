# 上线后 72 小时监控方案

## 0-2 小时

- 监控 `/healthz`、DB、Redis、配置读取、今日关卡分发。
- 关注 `VERIFYING` 堆积、solver 失败率、move-log 非法格式拒绝数。
- 广告回调按 `request_id` 监控重复率和失败原因。

## 2-24 小时

- 监控公共榜写入量、省份榜分布、`ghosted=true` 占比。
- 对比 `level_start`、`tile_click`、`level_success`、`verify_result` 漏斗。
- 检查战报接口、埋点批量接口、配置缓存命中率。

## 24-72 小时

- 复盘第二关通关率、道具使用率、广告频控命中率。
- 检查回滚和灰度操作审计完整性。
- 汇总风控误杀样本，确认解除限流流程可追踪。

## 告警阈值

- `/healthz` 连续 3 次 degraded。
- `verify_result` 失败率 10 分钟内超过 5%。
- move-log 重复上报率超过 8%。
- 公共榜写入量低于过去 3 日同小时均值 50%。
