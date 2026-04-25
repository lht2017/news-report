"""
FastAPI 应用入口
"""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.core.config import settings
from app.core.database import init_databases, close_databases, init_postgres_tables
from app.api.v1 import news, dm, stocks, subscribes, user
from app.tasks.scheduler import task_scheduler
from app.tasks.push_tasks import trading_calendar
from app.services.subscribe_listener import subscribe_listener


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("正在启动应用...")
    
    init_databases()
    
    await init_postgres_tables()
    
    await trading_calendar.load_trading_days()
    
    task_scheduler.init_scheduler()
    task_scheduler.setup_default_jobs()
    task_scheduler.start()
    
    listener_task = asyncio.create_task(subscribe_listener.start())
    
    logger.info("应用启动完成")
    
    yield
    
    logger.info("正在关闭应用...")
    
    subscribe_listener.stop()
    task_scheduler.stop()
    
    await close_databases()
    logger.info("应用已关闭")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="财经资讯聚合平台 API",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(news.router, prefix=f"{settings.API_PREFIX}/news", tags=["新闻"])
app.include_router(dm.router, prefix=f"{settings.API_PREFIX}/dm", tags=["董秘问答"])
app.include_router(stocks.router, prefix=f"{settings.API_PREFIX}/stocks", tags=["股票"])
app.include_router(subscribes.router, prefix=f"{settings.API_PREFIX}/subscribes", tags=["订阅"])
app.include_router(user.router, prefix=f"{settings.API_PREFIX}/user", tags=["用户"])


@app.get("/", summary="根路径")
async def root():
    """根路径健康检查"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/health", summary="健康检查")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


@app.get("/tasks", summary="获取定时任务列表")
async def get_tasks():
    """获取所有定时任务状态"""
    jobs = task_scheduler.get_jobs()
    return {
        "tasks": [
            {
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time) if job.next_run_time else None,
                "trigger": str(job.trigger),
            }
            for job in jobs
        ]
    }


@app.post("/tasks/{job_id}/pause", summary="暂停定时任务")
async def pause_task(job_id: str):
    """暂停指定定时任务"""
    task_scheduler.pause_job(job_id)
    return {"message": f"任务 {job_id} 已暂停"}


@app.post("/tasks/{job_id}/resume", summary="恢复定时任务")
async def resume_task(job_id: str):
    """恢复指定定时任务"""
    task_scheduler.resume_job(job_id)
    return {"message": f"任务 {job_id} 已恢复"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
