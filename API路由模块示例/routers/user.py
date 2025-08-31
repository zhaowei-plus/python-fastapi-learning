#!/usr/bin/python3
# -*- coding: utf-8 -*-
# @Author: Hui
# @File: user.py
# @Desc: { 用户模块路由 }
# @Date: 2024/06/28 11:47
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from handers import UserHandler

user_router = APIRouter()

# 使用 Pydantic 模型定义请求和响应数据结构
class UserCreate(BaseModel):
    username: str = Field(..., examples="张三")
    password: str = Field(..., min_length=8, examples="strongpassword")

class UserResponse(BaseModel):
    id: str
    username: str

user_router.add_api_route(
    "/users/register",
    UserHandler.register,
    methods=["POST"],
    summary="用户注册",
    response_model=UserResponse,
    status_code=201, # TODO: HTTP状态码
)
user_router.add_api_route(
    "/users/login", UserHandler.login, methods=["POST"], summary="用户登陆"
)
user_router.add_api_route(
    "/users", UserHandler.get_users, methods=["GET"], summary="获取用户列表"
)
user_router.add_api_route(
    "/users/{user_id}", UserHandler.get_user_detail, methods=["GET"], summary="用户详情"
)
