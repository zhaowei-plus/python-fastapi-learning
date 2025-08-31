
import time
import redis
import datetime
from types import Literal

from fastapi import FastAPI
from pydantic import BaseModel
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.redis import RedisJobStore
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

# 创建SQlLite任务存储器
jobstores = {
    "default": SQLAlchemyJobStore(url="sqlite:///jobs.db"),
}

# 配置redis连接
redis_client = redis.Redis(host="redis", port=6379, db=0)
jobstores = {
    # 当使用RedisJobStore时，如果Redis服务器重启，定时任务因为RedisJobStore默认将任务序列化后持久存储在Redis中，只要Redis配置了持久化（RDB/AOF），重启后任务信息可以恢复
    'default': RedisJobStore(redis=redis_client),
}

app = FastAPI()

# get请求
@app.get("/") # 访问路径：http://127.0.0.1:8000
def read_root():
    return { "message": "Hello, FastAPI" }

# get请求：获取路径参数
@app.get("/items/{item_id}") # 访问路径：http://127.0.0.1:8000/items/3
def read_item(item_id: int):
    return { "item_id": item_id }

# get：查询参数 ? 后面的参数
@app.get("/items/") # http://127.0.0.1:8000/items/?skip=20&limit=5
def read_items(skip: int = 0, limit: int = 10):
    return { "skip": skip, "limit": limit }


# 定义任务模型参数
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

class TaskConfig(BaseModel):
    task_name: str
    interval: int  # 执行间隔

# 创建分布式调度器
scheduler = BackgroundScheduler()
scheduler.start()



# 优惠卷过期处理
def expire_coupons():
    with redis_client.lock("coupon_expire_lock", timeout=30):
        print("执行优惠卷过期处理...")
        # 连接数据库执行更新操作

# 分布式日志清理系统
def clean_log_files():
    leader_key = "log_clean_leader"

    # 竞选主节点
    if redis_client.exists(leader_key, "active"):
        redis_client.expire(leader_key, 1800) # 持有30分钟领导权
        print("当前节点成为leader执行日志清理")
        # 执行实际的清理动作
    else:
        print("当前节点为follower")


# 任务监控和告警
def monitoring_wrapper(job_func):
    # 闭包
    def wrapper(*args, **kwargs):
        start = time.time()
        status = "none"
        result = None
        try:
            result = job_func(*args, **kwargs)
            status = "success"
        except Exception as e:
            status = "failed"
            # 发送异常告警
            # send_alert(f"任务失败:{str(e)}")
        finally:
            # TODO：打印运行时间和状态
            duration = time.time() - start
            # log_execution(job_id, status, duration)
            print(f"任务状态:{status}")
        return result
    return wrapper

@app.post("/schedule")
def create_scheduled_task(config: TaskConfig):
    # 问题：
    # 1、任务重复执行：
    #     1）未正确设置分布式锁 -> 可使用Redis的原子操作确保锁机制可靠
    #     2）锁超时时间，小于任务执行时间 -> 根据任务执行时间动态调整锁超时
    def job_function():
        print("job_function:", datetime.datetime.now())
        # 获取分布式锁
        with redis_client.lock(f"lock:{config.task_name}", timeout=10):
            print(f"执行任务：{config.task_name}")
            # 实际任务处理逻辑，如：电商优惠券过期系统

    # redis心跳检测：
    # 更新最近心跳时间
    # redis_client.setex(f"heartbeat:{node_id}", 30, "alive")

    # if not redis_client.exists(f"heartbeat:{node}"):
    #     print(f"{node}节点失效，触发故障转移")


    # 添加定时任务
    scheduler.add_job(
        job_function,
        "interval",
        seconds=config.interval,
        id=config.task_name,
        replace_existing=True,
    )

    # 添加优惠卷过期处理：每天凌晨2点批量作废过期优惠卷
    if not scheduler.get_job("coupon_expiration"):
        scheduler.add_job(
            # 使用装饰器监控应用执行状态
            monitoring_wrapper(expire_coupons),
            "cron",
            hour=2,
            minute=0,
            id="coupon_expiration",
        )

    # 添加日志清理处理：每30分钟清理过期日志
    scheduler.add_job(
        # 使用装饰器监控应用执行状态
        monitoring_wrapper(clean_log_files),
        "interval",
        minutes=30,
        id="clean_log_files", # 唯一ID
    )
    # 修改定时任务：将日志清理时间调整为45分钟间隔
    scheduler.modify_job(
        job_id="clean_log_files",
        trigger="interval",
        minutes=45, # 修改为45每次
    )

    return {"status": "scheduled", "task": config.task_name}


# 动态扩缩容策略: 根据负载动态调整任务密度（即调用间隔）
def dynamic_scaling():
    current_load = 71 # get_system_load() # 获取当前负载运行密度

    if current_load > 70:
        # 降低任务频率
        for job in scheduler.get_jobs():
            if job.id.startswith("batch_"):
                # 动态计算取最小间隔
                new_interval = min(300, job.trigger.interval * 1.5)
                scheduler.modify_job(job.id, minutes=new_interval)


class TaskLog(BaseModel):
    job_id: str
    status: Literal["success", "failed"]
    timestamp: datetime
    duration: float


@app.post("/log")
def save_log(log: TaskLog):
    # 保存日志记录
    redis_client.lpush("task_logs", log.json())

@app.on_event("startup")
def init_scheduler():
    """应用启动时初始化调度器"""
    scheduler.start()
    print("APScheduler started")

# 确保服务停止时释放资源
@app.on_event("shutdown")
def shutdown_scheduler():
    """应用关闭时安全停止调度器"""
    scheduler.shutdown()
    print("APScheduler stopped")
