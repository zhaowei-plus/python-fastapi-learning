# 应用服务模块
import uvicorn
from fastapi import FastAPI
from routers import api_router
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    await shutdown()


app = FastAPI(lifespan=lifespan, routes=api_router.routes, description="APIRouter模块路由Demo")

async def startup():
    # 初始化路由
    app.include_router(api_router)

    # 初始化资源...


async def shutdown():
    print("释放资源")
    print("Shutting down...")


def main():
    uvicorn.run(app)


if __name__ == "__main__":
    main()



