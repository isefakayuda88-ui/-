# 《麻将胡了》AI 约束
栈：小游戏端 TS+Canvas/WebGL；运营后台 Vite+Vue3+TS+Element Plus+Pinia；后端 FastAPI+Pydantic v2+SQLModel+PostgreSQL+Redis。
红线：关卡、底槽、三消数、道具、广告频控、风控阈值、状态、分享文案全配置化；榜单只认服务端重放 verified；关卡版本不可变，可灰度/回滚。
行为：先列假设；先写验收再实现；只改目标最少代码；不得丢 tile_id/layer/x/y/type/slot_hash。
