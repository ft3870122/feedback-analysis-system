-- 确认vector扩展已安装
CREATE EXTENSION IF NOT EXISTS vector;

-- 创建向量索引（如果不存在）
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_indexes 
        WHERE indexname = 'idx_feedback_vector'
    ) THEN
        CREATE INDEX idx_feedback_vector 
        ON t_customer_feedback 
        USING ivfflat (feedback_vector vector_cosine_ops);
    END IF;
END
$$;

-- 优化向量索引
ALTER INDEX idx_feedback_vector 
SET (ivfflat.probes = 10);

-- 配置向量搜索参数
SET enable_seqscan = off;
SET ivfflat.probes = 10;