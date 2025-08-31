from celery import Celery
from pydantic import BaseModel

app = Celery(
    'tasks',
    broker='redis://redis-service:6379/0',
    backend='redis://redis-service:6379/1'
)


class ProcessRequest(BaseModel):
    user_id: int
    data: str


@app.task
def process_data(request: dict):
    # 使用 Pydantic 验证输入数据
    validated = ProcessRequest(**request)

    # 模拟耗时操作
    result = f"Processed {validated.data} for user {validated.user_id}"

    # 返回处理结果
    return {"status": "success", "result": result}
