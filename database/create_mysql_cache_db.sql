-- MySQL 数据库创建脚本（兼容 MySQL 5.8）
-- 版本: MySQL 5.8
-- 用途: API缓存匹配功能

-- 1. 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS api_cache_db 
DEFAULT CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE api_cache_db;

-- 2. 创建API缓存表（修复 MySQL 5.8 TIMESTAMP 限制）
CREATE TABLE IF NOT EXISTS api_cache (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    
    -- URL模式相关
    url_pattern VARCHAR(500) NOT NULL UNIQUE COMMENT 'URL模式，如 http://<<localhost>>/BLEDevice/{xxx_id}/findBike',
    method VARCHAR(10) DEFAULT 'GET' COMMENT 'HTTP方法: GET, POST, PUT, DELETE',
    
    -- 请求信息
    path_template VARCHAR(300) COMMENT '路径模板，如 /BLEDevice/{xxx_id}/findBike',
    path_params TEXT COMMENT '路径参数JSON，如 {"xxx_id": "string"}',
    query_params TEXT COMMENT '查询参数JSON',
    
    -- 缓存的脚本数据（Hoppscotch格式）
    hoppscotch_script TEXT NOT NULL COMMENT '完整的Hoppscotch可导入脚本（JSON格式）',
    test_case_name VARCHAR(200) COMMENT '测试用例名称',
    
    -- AI生成信息（可选，用于追溯）
    generated_by_ai TINYINT(1) DEFAULT 1 COMMENT '是否由AI生成: 1=是, 0=否',
    ai_model VARCHAR(100) COMMENT '使用的AI模型名称',
    ai_prompt TEXT COMMENT '使用的提示词',
    
    -- 元数据（修复：只有一个TIMESTAMP使用CURRENT_TIMESTAMP）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME DEFAULT NULL COMMENT '更新时间',
    last_used_at DATETIME DEFAULT NULL COMMENT '最后使用时间',
    use_count INT DEFAULT 0 COMMENT '使用次数',
    
    -- 质量评分（可选）
    quality_score DECIMAL(3,2) DEFAULT 0.00 COMMENT '质量评分 0.00-1.00',
    verified TINYINT(1) DEFAULT 0 COMMENT '是否经过人工验证: 1=是, 0=否',
    
    -- 标签和分类
    tags TEXT COMMENT '标签JSON数组，如 ["BLE", "设备管理"]',
    category VARCHAR(100) COMMENT '分类',
    
    -- 索引
    INDEX idx_url_pattern (url_pattern),
    INDEX idx_method (method),
    INDEX idx_last_used (last_used_at),
    INDEX idx_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='API缓存表';

-- 3. 创建触发器来自动更新 updated_at
DELIMITER $$

CREATE TRIGGER trg_api_cache_update_time
BEFORE UPDATE ON api_cache
FOR EACH ROW
BEGIN
    SET NEW.updated_at = NOW();
END$$

DELIMITER ;

-- 4. 创建缓存统计视图（可选）
CREATE OR REPLACE VIEW v_cache_stats AS
SELECT 
    COUNT(*) as total_cached,
    SUM(use_count) as total_hits,
    AVG(quality_score) as avg_quality,
    SUM(CASE WHEN verified = 1 THEN 1 ELSE 0 END) as verified_count,
    MAX(last_used_at) as last_activity
FROM api_cache;

-- 5. 插入示例数据（可选，用于测试）
INSERT INTO api_cache (
    url_pattern, 
    method, 
    path_template,
    hoppscotch_script, 
    test_case_name,
    ai_model,
    quality_score,
    verified,
    tags,
    category,
    updated_at
) VALUES 
(
    'http://<<localhost>>/BLEDevice/{xxx_id}/findBike',
    'GET',
    '/BLEDevice/{xxx_id}/findBike',
    '{"name":"查找自行车","method":"GET","url":"http://localhost:8080/BLEDevice/{{xxx_id}}/findBike","headers":[],"body":{}}',
    '查找自行车设备',
    'zhipuai-glm-4',
    0.95,
    1,
    '["BLE", "设备管理"]',
    '设备API',
    NOW()
),
(
    'http://<<localhost>>/User/{id}/profile',
    'GET',
    '/User/{id}/profile',
    '{"name":"获取用户信息","method":"GET","url":"http://localhost:8080/User/{{id}}/profile","headers":[],"body":{}}',
    '获取用户资料',
    'zhipuai-glm-4',
    0.90,
    1,
    '["用户", "资料"]',
    '用户API',
    NOW()
);

-- 6. 查询缓存统计
SELECT * FROM v_cache_stats;

-- 7. 查询所有缓存条目
SELECT 
    id,
    url_pattern,
    method,
    test_case_name,
    use_count,
    quality_score,
    verified,
    DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_at,
    DATE_FORMAT(updated_at, '%Y-%m-%d %H:%i:%s') as updated_at,
    DATE_FORMAT(last_used_at, '%Y-%m-%d %H:%i:%s') as last_used_at
FROM api_cache
ORDER BY use_count DESC;

-- 8. 显示表结构
DESCRIBE api_cache;

-- 9. 显示触发器
SHOW TRIGGERS LIKE 'api_cache';
