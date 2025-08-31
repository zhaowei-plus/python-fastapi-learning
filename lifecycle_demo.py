import time
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware # CORS 跨域资源共享，是浏览器的安全机制，阻止跨域请求，除非后端明确允许
from pydantic import BaseModel
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import contextmanager, asynccontextmanager

# 创建分布式调度器
scheduler = BackgroundScheduler()


############## FastAPI中间件 #####################
# @app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """计算接口处理时间"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time) # headers中返回接口处理耗时
    return response

# @app.get("/middleware_demo")
async def middleware_demo(request: Request):
    return {"demo": "middleware_demo"}


############## FastAPI生命周期管理 #####################
# @app.on_event("startup")
def init_scheduler():
    """应用启动时初始化调度器"""
    scheduler.start()
    print("APScheduler started")

# 确保服务停止时释放资源
# @app.on_event("shutdown")
def shutdown_scheduler():
    """应用关闭时安全停止调度器"""
    scheduler.shutdown()
    print("APScheduler stopped")


app = FastAPI(description="生命周期Demo")


# 添加 CORS 中间件
"""
CORS： 跨域资源共享，是浏览器的安全机制，阻止跨域请求，除非后端明确允许
前端和后端不在同一个“源”（协议/域名/端口不同）
通过设置 HTTP 响应头 Access-Control-Allow-*来允许跨域，FastAPI 使用 CORSMiddleware


allow_origins 可以设置允许多个特定域名访问：
allow_origins = [
    "http://localhost:3000",
    "https://your-production-frontend.com",
    "https://admin.yoursite.com"
]
"""
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 允许所有来源，但有安全风险，生产环境慎用！
    allow_credentials=True, # 当启用了 allow_credentials=True， allow_origins=["*"]是无效的
    # allow_credentials=True 用于是否允许浏览器在跨域请求中携带凭据（Credentials），比如 Cookies、HTTP 认证（如 Authorization 头）等信息
    allow_methods=["*"], # 允许所有方法
    allow_headers=["*"], # 允许所有头部
)

def main():
    uvicorn.run(app)

# Pydantic 模型定义
class TaskConfig(BaseModel):
    task_id: str
    crontab: str
    target_endpoint: str

# 核心API端点
# @app.get("/")
# @app.post("/tasks")
# @app.put("/")
# @app.delete("/")
async def create_task(config: TaskConfig):
    return []


# fastapi新推荐的上下文管理器写法

async def init_setup():
    """初始化配置"""
    print("初始化日志、数据库...")

#  @app.on_event("startup")
async def startup():
    """应用启动前处理"""
    await init_setup()

# @app.on_event("shutdown")
async def shutdown():
    """应用关闭时处理"""
    print("关闭数据库连接等...")
    print("Shutting down")


@asynccontextmanager
async def lifespan_demo(app: FastAPI):
    # 启动应用
    await startup()

    yield

    # 应用关闭
    await shutdown()

app = FastAPI(description="生命周期Demo", lifespan=lifespan_demo)

def main():
    uvicorn.run(app)

if __name__ == '__main__':
    main()