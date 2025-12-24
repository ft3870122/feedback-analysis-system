-- 创建扩展
CREATE EXTENSION IF NOT EXISTS vector;

-- 创建表
CREATE TABLE IF NOT EXISTS t_customer_feedback (
    id SERIAL PRIMARY KEY,
    feedback_text TEXT NOT NULL,
    user_region VARCHAR(50),
    feedback_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    feedback_vector VECTOR(768),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS t_tag_rule_pg (
    id SERIAL PRIMARY KEY,
    tag_name VARCHAR(100) NOT NULL,
    tag_type VARCHAR(20) NOT NULL, -- 'explicit' or 'implicit'
    keywords TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS t_feedback_tag_pg (
    id SERIAL PRIMARY KEY,
    feedback_id INTEGER REFERENCES t_customer_feedback(id),
    tag_id INTEGER REFERENCES t_tag_rule_pg(id),
    match_type VARCHAR(20) NOT NULL, -- 'keyword' or 'vector'
    match_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_feedback_vector ON t_customer_feedback USING ivfflat (feedback_vector vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_feedback_time ON t_customer_feedback(feedback_time);
CREATE INDEX IF NOT EXISTS idx_tag_name ON t_tag_rule_pg(tag_name);
CREATE INDEX IF NOT EXISTS idx_feedback_tag ON t_feedback_tag_pg(feedback_id, tag_id);