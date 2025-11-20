"""
FastAPI记忆存储服务
提供RESTful API用于存储和检索记忆数据
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import hashlib
import json
import time
from datetime import datetime, timedelta
import logging
from contextlib import asynccontextmanager
import sqlite3
import aiosqlite

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 数据模型
class MemoryRequest(BaseModel):
    """记忆请求模型"""
    request: str = Field(..., description="请求内容")
    parameters: str = Field(..., description="参数内容")
    response: str = Field(..., description="响应内容")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="元数据")


class MemoryResponse(BaseModel):
    """记忆响应模型"""
    cache_key: str = Field(..., description="缓存键")
    params: MemoryRequest = Field(..., description="参数")
    result: Dict[str, Any] = Field(..., description="结果")
    created_at: datetime = Field(..., description="创建时间")
    last_accessed: datetime = Field(..., description="最后访问时间")
    access_count: int = Field(..., description="访问次数")


class MemoryQuery(BaseModel):
    """记忆查询模型"""
    request: str = Field(..., description="请求内容")
    parameters: str = Field(..., description="参数内容")
    response: str = Field(..., description="响应内容")


class MemoryStats(BaseModel):
    """记忆统计模型"""
    total_entries: int = Field(..., description="总条目数")
    total_queries: int = Field(..., description="总查询次数")
    cache_hits: int = Field(..., description="缓存命中次数")
    cache_misses: int = Field(..., description="缓存未命中次数")
    hit_rate_percent: float = Field(..., description="命中率")
    cache_size_mb: float = Field(..., description="缓存大小(MB)")


# 数据库连接管理
class DatabaseManager:
    """数据库管理器"""

    def __init__(self, db_path: str = "memory_cache.db"):
        self.db_path = db_path

    async def initialize_database(self):
        """初始化数据库"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS memory_cache (
                    cache_key TEXT PRIMARY KEY,
                    params_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    access_count INTEGER DEFAULT 1,
                    expires_at TIMESTAMP
                )
            """)

            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_expires_at ON memory_cache(expires_at)
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS query_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query_date DATE DEFAULT CURRENT_DATE,
                    total_queries INTEGER DEFAULT 0,
                    cache_hits INTEGER DEFAULT 0,
                    cache_misses INTEGER DEFAULT 0
                )
            """)

            await db.commit()
            logger.info("数据库初始化完成")

    async def store_memory(self, cache_key: str, params: Dict[str, Any], result: Dict[str, Any], ttl_hours: int = 24):
        """存储记忆数据"""
        expires_at = datetime.now() + timedelta(hours=ttl_hours)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO memory_cache
                (cache_key, params_json, result_json, created_at, last_accessed, access_count, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                cache_key,
                json.dumps(params, ensure_ascii=False),
                json.dumps(result, ensure_ascii=False),
                datetime.now(),
                datetime.now(),
                1,
                expires_at
            ))
            await db.commit()

    async def query_memory(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """查询记忆数据"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT params_json, result_json, created_at, last_accessed, access_count
                FROM memory_cache
                WHERE cache_key = ? AND expires_at > ?
            """, (cache_key, datetime.now()))

            row = await cursor.fetchone()

            if row:
                # 更新访问统计
                await db.execute("""
                    UPDATE memory_cache
                    SET last_accessed = ?, access_count = access_count + 1
                    WHERE cache_key = ?
                """, (datetime.now(), cache_key))
                await db.commit()

                return {
                    "params_json": row[0],
                    "result_json": row[1],
                    "created_at": row[2],
                    "last_accessed": row[3],
                    "access_count": row[4]
                }

            return None

    async def cleanup_expired(self):
        """清理过期数据"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                DELETE FROM memory_cache WHERE expires_at <= ?
            """, (datetime.now(),))

            deleted_count = cursor.rowcount
            await db.commit()

            if deleted_count > 0:
                logger.info(f"清理了 {deleted_count} 个过期记忆条目")

    async def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        async with aiosqlite.connect(self.db_path) as db:
            # 获取总条目数
            cursor = await db.execute("SELECT COUNT(*) FROM memory_cache WHERE expires_at > ?", (datetime.now(),))
            total_entries = (await cursor.fetchone())[0]

            # 获取缓存大小
            cursor = await db.execute("""
                SELECT SUM(LENGTH(params_json) + LENGTH(result_json)) FROM memory_cache WHERE expires_at > ?
            """, (datetime.now(),))
            cache_size_bytes = (await cursor.fetchone())[0] or 0
            cache_size_mb = cache_size_bytes / 1024 / 1024

            # 获取今日统计
            cursor = await db.execute("""
                SELECT total_queries, cache_hits, cache_misses
                FROM query_stats
                WHERE query_date = DATE('now')
            """)
            stats_row = await cursor.fetchone()

            if stats_row:
                total_queries, cache_hits, cache_misses = stats_row
            else:
                total_queries, cache_hits, cache_misses = 0, 0, 0

            hit_rate = (cache_hits / total_queries * 100) if total_queries > 0 else 0

            return {
                "total_entries": total_entries,
                "total_queries": total_queries,
                "cache_hits": cache_hits,
                "cache_misses": cache_misses,
                "hit_rate_percent": round(hit_rate, 2),
                "cache_size_mb": round(cache_size_mb, 2)
            }

    async def update_query_stats(self, is_hit: bool):
        """更新查询统计"""
        async with aiosqlite.connect(self.db_path) as db:
            # 更新或插入今日统计
            if is_hit:
                await db.execute("""
                    INSERT INTO query_stats (query_date, total_queries, cache_hits, cache_misses)
                    VALUES (DATE('now'), 1, 1, 0)
                    ON CONFLICT(query_date) DO UPDATE SET
                    total_queries = total_queries + 1,
                    cache_hits = cache_hits + 1
                """)
            else:
                await db.execute("""
                    INSERT INTO query_stats (query_date, total_queries, cache_hits, cache_misses)
                    VALUES (DATE('now'), 1, 0, 1)
                    ON CONFLICT(query_date) DO UPDATE SET
                    total_queries = total_queries + 1,
                    cache_misses = cache_misses + 1
                """)
            await db.commit()


# 全局数据库管理器
db_manager = DatabaseManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    await db_manager.initialize_database()
    logger.info("FastAPI记忆服务启动")

    yield

    # 关闭时清理
    await db_manager.cleanup_expired()
    logger.info("FastAPI记忆服务关闭")


# 创建FastAPI应用
app = FastAPI(
    title="记忆存储服务",
    description="基于FastAPI的记忆存储和检索API",
    version="1.0.0",
    lifespan=lifespan
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def generate_cache_key(params: Dict[str, Any]) -> str:
    """生成缓存键"""
    # 规范化参数
    normalized_params = {
        "request": params.get("request", "").strip().lower(),
        "parameters": params.get("parameters", "").strip().lower(),
        "response": params.get("response", "").strip().lower()
    }

    # 生成MD5哈希
    param_str = json.dumps(normalized_params, sort_keys=True, ensure_ascii=False)
    cache_key = hashlib.md5(param_str.encode('utf-8')).hexdigest()

    return cache_key


# API端点
@app.post("/memory/store", response_model=Dict[str, Any])
async def store_memory(request: MemoryRequest):
    """存储记忆数据"""
    try:
        # 生成缓存键
        params = {
            "request": request.request,
            "parameters": request.parameters,
            "response": request.response,
            "metadata": request.metadata or {}
        }
        cache_key = generate_cache_key(params)

        # 准备结果数据
        result = {
            "stored_at": datetime.now().isoformat(),
            "cache_key": cache_key,
            "params": params,
            "status": "stored"
        }

        # 存储到数据库
        await db_manager.store_memory(cache_key, params, result)

        logger.info(f"存储记忆数据: {cache_key[:8]}...")

        return {
            "success": True,
            "cache_key": cache_key,
            "message": "记忆数据存储成功",
            "stored_at": result["stored_at"]
        }

    except Exception as e:
        logger.error(f"存储记忆数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"存储失败: {str(e)}")


@app.post("/memory/query", response_model=Dict[str, Any])
async def query_memory(query: MemoryQuery):
    """查询记忆数据"""
    try:
        # 生成缓存键
        params = {
            "request": query.request,
            "parameters": query.parameters,
            "response": query.response
        }
        cache_key = generate_cache_key(params)

        # 查询数据库
        memory_data = await db_manager.query_memory(cache_key)

        if memory_data:
            # 缓存命中
            await db_manager.update_query_stats(is_hit=True)

            logger.info(f"记忆缓存命中: {cache_key[:8]}...")

            return {
                "success": True,
                "cache_hit": True,
                "cache_key": cache_key,
                "params": json.loads(memory_data["params_json"]),
                "result": json.loads(memory_data["result_json"]),
                "created_at": memory_data["created_at"],
                "last_accessed": memory_data["last_accessed"],
                "access_count": memory_data["access_count"],
                "message": "记忆缓存命中"
            }
        else:
            # 缓存未命中
            await db_manager.update_query_stats(is_hit=False)

            logger.info(f"记忆缓存未命中: {cache_key[:8]}...")

            return {
                "success": True,
                "cache_hit": False,
                "cache_key": cache_key,
                "message": "记忆缓存未命中"
            }

    except Exception as e:
        logger.error(f"查询记忆数据失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@app.get("/memory/stats", response_model=MemoryStats)
async def get_memory_stats():
    """获取记忆统计信息"""
    try:
        stats = await db_manager.get_stats()
        return MemoryStats(**stats)
    except Exception as e:
        logger.error(f"获取统计信息失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")


@app.delete("/memory/clear")
async def clear_memory():
    """清空记忆缓存"""
    try:
        async with aiosqlite.connect(db_manager.db_path) as db:
            await db.execute("DELETE FROM memory_cache")
            await db.commit()

        logger.info("记忆缓存已清空")

        return {
            "success": True,
            "message": "记忆缓存已清空"
        }

    except Exception as e:
        logger.error(f"清空记忆缓存失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"清空失败: {str(e)}")


@app.post("/memory/cleanup")
async def cleanup_expired_memory():
    """清理过期记忆"""
    try:
        await db_manager.cleanup_expired()

        return {
            "success": True,
            "message": "过期记忆清理完成"
        }

    except Exception as e:
        logger.error(f"清理过期记忆失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"清理失败: {str(e)}")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "memory-storage"
    }


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "记忆存储服务",
        "version": "1.0.0",
        "description": "基于FastAPI的记忆存储和检索服务",
        "endpoints": {
            "store": "/memory/store",
            "query": "/memory/query",
            "stats": "/memory/stats",
            "clear": "/memory/clear",
            "cleanup": "/memory/cleanup",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    import uvicorn

    print("🚀 启动FastAPI记忆存储服务...")
    print("📡 服务地址: http://localhost:8000")
    print("📖 API文档: http://localhost:8000/docs")

    uvicorn.run(
        "fastapi_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )