# FastAPi

```bash
# 安装依赖
pip install -r requirements.txt

# 或者
pip install fastapi "uvicorn[standard]" pydantic fastapi-mcp

# 启动 FastAPI
# uvicorn [文件名:实例名] --reload(开发自动更新)
uvicorn main:app --reload
```

## FastAPI应用生命周期

## Pydantic

校验工具，实体继承BaseModel，会自动验证请求参数和响应格式

## 中间件

## 错误处理

## ASGI 服务器

## 文档系统

自动生成的交互式 API 文档（由 Swagger UI生成）： http://127.0.0.1:8000/docs
自动生成的API 文档（由 ReDoc 生成） ：http://127.0.0.1:8000/redoc


生产环境可以使用 Uvicorn 或者 Hypercorn

# APScheduler

定时任务管理系统是现代Web应用中不可或缺的部分。APScheduler是Python生态中强大的任务调度库，核心特性如下：
- 任务持久化：支持内存、SQLAlchemy、Redis等多种存储方式
- 灵活触发器：支持时间间隔、特定日期、Corn表达式等多种触发方式
- 分布式支持：可以多进程环境中协调任务执行
- 轻量级：核心逻辑资源包很小

参考文章：https://juejin.cn/post/7538959507326943266


[Python异步框架大战：FastAPI、Sanic、Tornado VS Go 的 Gin](https://juejin.cn/post/7282683504273440808?searchId=20250826194314BEF8E471F969F9A90662)