"""
工作流模块 - 记忆节点
实现基于参数的记忆查询功能
"""

import hashlib
import json
import time
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class MemoryStore:
    """记忆存储类"""

    def __init__(self):
        self.memory_cache = {}  # 内存缓存
        self.cache_stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "total_entries": 0
        }
        self.max_cache_size = 10000  # 最大缓存条目数
        self.cache_ttl_hours = 24    # 缓存有效期（小时）

    def generate_cache_key(self, params: Dict[str, Any]) -> str:
        """
        根据参数生成缓存键

        Args:
            params: 输入参数字典

        Returns:
            str: 缓存键
        """
        # 创建参数的规范化字符串表示
        normalized_params = {
            "request": params.get("request", "").strip().lower(),
            "parameters": params.get("parameters", "").strip().lower(),
            "response": params.get("response", "").strip().lower()
        }

        # 生成MD5哈希作为缓存键
        param_str = json.dumps(normalized_params, sort_keys=True, ensure_ascii=False)
        cache_key = hashlib.md5(param_str.encode('utf-8')).hexdigest()

        return cache_key

    def store_in_memory(self, params: Dict[str, Any], result: Dict[str, Any]) -> str:
        """
        将参数和结果存储到内存中

        Args:
            params: 输入参数
            result: 处理结果

        Returns:
            str: 缓存键
        """
        cache_key = self.generate_cache_key(params)

        # 检查缓存大小限制
        if len(self.memory_cache) >= self.max_cache_size:
            self._cleanup_old_entries()

        # 存储到缓存
        cache_entry = {
            "params": params,
            "result": result,
            "created_at": datetime.now(),
            "last_accessed": datetime.now(),
            "access_count": 1
        }

        self.memory_cache[cache_key] = cache_entry
        self.cache_stats["total_entries"] = len(self.memory_cache)

        logger.info(f"存储到记忆缓存: {cache_key[:8]}...")
        return cache_key

    def query_memory(self, params: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], bool]:
        """
        根据参数查询记忆缓存

        Args:
            params: 查询参数

        Returns:
            Tuple[Optional[Dict], bool]: (查询结果, 是否命中缓存)
        """
        self.cache_stats["total_queries"] += 1
        cache_key = self.generate_cache_key(params)

        # 检查缓存中是否存在
        if cache_key in self.memory_cache:
            cache_entry = self.memory_cache[cache_key]

            # 检查缓存是否过期
            if self._is_cache_valid(cache_entry):
                # 更新访问信息
                cache_entry["last_accessed"] = datetime.now()
                cache_entry["access_count"] += 1

                self.cache_stats["cache_hits"] += 1
                logger.info(f"记忆缓存命中: {cache_key[:8]}...")
                return cache_entry["result"], True
            else:
                # 缓存过期，删除
                del self.memory_cache[cache_key]
                self.cache_stats["total_entries"] = len(self.memory_cache)
                logger.info(f"记忆缓存过期: {cache_key[:8]}...")

        self.cache_stats["cache_misses"] += 1
        logger.info(f"记忆缓存未命中: {cache_key[:8]}...")
        return None, False

    def _is_cache_valid(self, cache_entry: Dict[str, Any]) -> bool:
        """检查缓存条目是否有效"""
        created_at = cache_entry["created_at"]
        expiry_time = created_at + timedelta(hours=self.cache_ttl_hours)
        return datetime.now() < expiry_time

    def _cleanup_old_entries(self):
        """清理过期的缓存条目"""
        current_time = datetime.now()
        expired_keys = []

        # 找出过期的条目
        for cache_key, cache_entry in self.memory_cache.items():
            if not self._is_cache_valid(cache_entry):
                expired_keys.append(cache_key)

        # 删除过期条目
        for key in expired_keys:
            del self.memory_cache[key]

        # 如果还是太大，按LRU策略删除
        if len(self.memory_cache) >= self.max_cache_size:
            self._cleanup_by_lru()

        self.cache_stats["total_entries"] = len(self.memory_cache)
        logger.info(f"清理缓存，删除 {len(expired_keys)} 个过期条目")

    def _cleanup_by_lru(self):
        """按LRU策略清理缓存"""
        # 按最后访问时间排序
        sorted_entries = sorted(
            self.memory_cache.items(),
            key=lambda x: x[1]["last_accessed"]
        )

        # 删除最旧的25%条目
        cleanup_count = max(1, len(sorted_entries) // 4)
        for i in range(cleanup_count):
            cache_key = sorted_entries[i][0]
            del self.memory_cache[cache_key]

    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        hit_rate = 0.0
        if self.cache_stats["total_queries"] > 0:
            hit_rate = (self.cache_stats["cache_hits"] / self.cache_stats["total_queries"]) * 100

        return {
            **self.cache_stats,
            "hit_rate_percent": round(hit_rate, 2),
            "cache_size_mb": round(len(str(self.memory_cache)) / 1024 / 1024, 2)
        }

    def clear_cache(self):
        """清空缓存"""
        self.memory_cache.clear()
        self.cache_stats = {
            "total_queries": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "total_entries": 0
        }
        logger.info("记忆缓存已清空")


class MemoryNode:
    """记忆节点 - LangGraph工作流的第一个节点"""

    def __init__(self, memory_store: Optional[MemoryStore] = None):
        self.memory_store = memory_store or MemoryStore()
        self.node_stats = {
            "total_processed": 0,
            "memory_hits": 0,
            "memory_misses": 0,
            "processing_time_total": 0.0
        }

    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理状态，查询记忆缓存

        Args:
            state: 输入状态，包含Excel处理后的数据

        Returns:
            Dict: 更新后的状态
        """
        start_time = time.time()
        self.node_stats["total_processed"] += 1

        logger.info("记忆节点开始处理")

        try:
            # 从状态中提取参数
            params = self._extract_params_from_state(state)

            if not params:
                logger.warning("状态中没有找到有效参数")
                return self._create_miss_response(state, "无效参数")

            # 查询记忆缓存
            cached_result, cache_hit = self.memory_store.query_memory(params)

            if cache_hit and cached_result:
                # 缓存命中，直接返回结果
                self.node_stats["memory_hits"] += 1
                logger.info(f"记忆缓存命中，直接返回结果")
                return self._create_hit_response(state, cached_result)
            else:
                # 缓存未命中，需要进入下一个节点
                self.node_stats["memory_misses"] += 1
                logger.info(f"记忆缓存未命中，进入下一个节点")
                return self._create_miss_response(state, "缓存未命中")

        except Exception as e:
            error_msg = f"记忆节点处理异常: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return self._create_error_response(state, error_msg)

        finally:
            # 更新处理时间统计
            processing_time = time.time() - start_time
            self.node_stats["processing_time_total"] += processing_time
            logger.info(f"记忆节点处理完成，用时: {processing_time:.3f}秒")

    def _extract_params_from_state(self, state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        从状态中提取查询参数

        Args:
            state: 输入状态

        Returns:
            Dict: 查询参数
        """
        # 从Excel处理结果中提取数据
        excel_data = state.get("excel_data", [])

        if not excel_data:
            return None

        # 如果有多行数据，使用第一行作为查询参数
        # 在实际应用中，可能需要更复杂的逻辑来处理多行数据
        first_row = excel_data[0] if excel_data else {}

        return {
            "request": first_row.get("request", ""),
            "parameters": first_row.get("parameters", ""),
            "response": first_row.get("response", ""),
            "row_index": first_row.get("row_index", 1),
            "total_rows": len(excel_data)
        }

    def _create_hit_response(self, original_state: Dict[str, Any], cached_result: Dict[str, Any]) -> Dict[str, Any]:
        """创建缓存命中响应"""
        return {
            **original_state,
            "memory_query_result": {
                "cache_hit": True,
                "cached_data": cached_result,
                "query_time": datetime.now().isoformat(),
                "next_action": "complete"  # 直接完成，无需进入下一个节点
            },
            "current_step": "memory_node_completed",
            "status": "memory_cache_hit"
        }

    def _create_miss_response(self, original_state: Dict[str, Any], reason: str) -> Dict[str, Any]:
        """创建缓存未命中响应"""
        return {
            **original_state,
            "memory_query_result": {
                "cache_hit": False,
                "miss_reason": reason,
                "query_time": datetime.now().isoformat(),
                "next_action": "proceed_to_next_node"  # 进入下一个节点
            },
            "current_step": "memory_node_completed",
            "status": "memory_cache_miss"
        }

    def _create_error_response(self, original_state: Dict[str, Any], error_msg: str) -> Dict[str, Any]:
        """创建错误响应"""
        return {
            **original_state,
            "memory_query_result": {
                "cache_hit": False,
                "error": error_msg,
                "query_time": datetime.now().isoformat(),
                "next_action": "error"
            },
            "current_step": "memory_node_error",
            "status": "memory_node_error",
            "errors": original_state.get("errors", []) + [error_msg]
        }

    def store_result(self, params: Dict[str, Any], result: Dict[str, Any]) -> str:
        """
        将处理结果存储到记忆中

        Args:
            params: 输入参数
            result: 处理结果

        Returns:
            str: 缓存键
        """
        cache_key = self.memory_store.store_in_memory(params, result)
        logger.info(f"结果已存储到记忆缓存: {cache_key[:8]}...")
        return cache_key

    def get_node_stats(self) -> Dict[str, Any]:
        """获取节点统计信息"""
        avg_processing_time = 0.0
        if self.node_stats["total_processed"] > 0:
            avg_processing_time = self.node_stats["processing_time_total"] / self.node_stats["total_processed"]

        return {
            **self.node_stats,
            "average_processing_time": round(avg_processing_time, 3),
            "cache_stats": self.memory_store.get_cache_stats()
        }

    def reset_stats(self):
        """重置统计信息"""
        self.node_stats = {
            "total_processed": 0,
            "memory_hits": 0,
            "memory_misses": 0,
            "processing_time_total": 0.0
        }


# 全局记忆存储实例（单例模式）
_global_memory_store = None

def get_global_memory_store() -> MemoryStore:
    """获取全局记忆存储实例"""
    global _global_memory_store
    if _global_memory_store is None:
        _global_memory_store = MemoryStore()
    return _global_memory_store

def create_memory_node() -> MemoryNode:
    """创建记忆节点实例（使用全局存储）"""
    return MemoryNode(get_global_memory_store())