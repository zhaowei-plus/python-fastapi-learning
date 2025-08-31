import uvicorn

from typing import Union

from fastapi import FastAPI
from pydantic import BaseModel

from fastapi_mcp import add_mcp_server

app = FastAPI()

# get请求
@app.get("/") # 访问路径：http://127.0.0.1:8000
def read_root():
    return {"message": "Hello, FastAPI"}

# get请求：获取路径参数
@app.get("/items/{item_id}") # 访问路径：http://127.0.0.1:8000/items/3
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}

# get：查询参数 ? 后面的参数
@app.get("/items/") # http://127.0.0.1:8000/items/?skip=20&limit=5
def read_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}


# Pydantic 模型定义：定义任务模型参数
class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

# Post: 请求体Body 与 Pydantic 模型
@app.post("/items/")
def create_item(item: Item):
    if item.tax:
        price_with_tax = item.price * item.tax
        return { "price_with_tax": price_with_tax }
    return item.dict()

@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    return {"item_id": item_id, "item_name": item.name}

class TaskConfig(BaseModel):
    task_name: str
    interval: int  # 执行间隔


if __name__ == "__main__":
    uvicorn.run(app)