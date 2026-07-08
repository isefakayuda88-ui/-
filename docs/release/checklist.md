# 上线准入 Checklist

## 服务端

- [x] 数据库迁移可执行：`python -m alembic upgrade head`
- [x] OpenAPI 快照已生成：`services/api/openapi.snapshot.json`
- [x] 排行榜只查询 `verified=true AND ghosted=false`
- [x] 关卡发布要求 solver 报告通过
- [x] 重放校验保留 `tile_id/layer/x/y/type/slot_hash`
- [x] 广告奖励按 `request_id` 幂等

## 前端

- [x] 小游戏端可构建：`pnpm build:game`
- [x] 运营后台可构建：`pnpm build:admin`
- [x] 关卡编辑器有 CanvasBoard、TilePalette、LayerPanel、SolverPanel、发布/回滚入口
- [x] 配置中心、风控审计、数据看板入口可见

## 合规

- [x] 战报文案不使用诱导分享表述
- [x] 省份归属保留来源和置信度
- [x] 风控幽灵限流对公共榜不可见
