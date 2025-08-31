from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # CORS（跨域资源共享）中间件


app = FastAPI()

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 允许所有前端地址
    allow_credentials=True,
    allow_methods=["*"], # 允许所有方法
    allow_headers=["*"], # 允许所有头部
)