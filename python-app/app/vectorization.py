"""
文本向量化模块
"""
import os
import numpy as np
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
from loguru import logger
from pydantic import BaseModel, Field


class Vectorizer:
    """文本向量化类，用于将文本转换为向量表示"""
    
    def __init__(self):
        """初始化向量化器"""
        self.logger = logger.bind(module="vectorization")
        
        # 获取向量模型名称
        self.model_name = os.getenv("VECTOR_MODEL", "all-MiniLM-L6-v2")
        
        # 初始化向量模型
        self.logger.info(f"加载向量模型: {self.model_name}")
        try:
            self.model = SentenceTransformer(self.model_name)
            self.logger.info("向量模型加载完成")
        except Exception as e:
            self.logger.exception(f"向量模型加载失败: {str(e)}")
            raise
        
        # 获取向量维度
        self.vector_dimension = self.model.get_sentence_embedding_dimension()
        self.logger.info(f"向量维度: {self.vector_dimension}")
    
    def vectorize_text(self, text: str) -> List[float]:
        """
        将文本转换为向量
        
        Args:
            text: 输入文本
            
        Returns:
            文本的向量表示
        """
        try:
            # 使用模型生成向量
            vector = self.model.encode(text, convert_to_numpy=True).tolist()
            
            # 确保向量维度正确
            if len(vector) != self.vector_dimension:
                self.logger.warning(f"向量维度不匹配: 期望 {self.vector_dimension}, 实际 {len(vector)}")
            
            return vector
            
        except Exception as e:
            self.logger.exception(f"文本向量化失败: {str(e)}")
            # 返回零向量作为 fallback
            return [0.0] * self.vector_dimension
    
    def vectorize_feedback_batch(self, feedback_ids: List[int], db_manager=None):
        """
        批量向量化反馈数据
        
        Args:
            feedback_ids: 反馈ID列表
            db_manager: 数据库管理器实例
        """
        if not feedback_ids:
            self.logger.warning("没有需要向量化的反馈数据")
            return
        
        if db_manager is None:
            self.logger.error("数据库管理器未提供")
            raise ValueError("数据库管理器未提供")
        
        self.logger.info(f"批量向量化{len(feedback_ids)}条反馈数据")
        
        # 从数据库获取反馈数据
        feedback_data = db_manager.get_feedback_data(feedback_ids)
        
        # 批量处理
        for feedback in feedback_data:
            try:
                # 跳过已有向量的反馈
                if feedback.get("feedback_vector") is not None:
                    continue
                
                # 获取文本
                text = feedback.get("feedback_text", "")
                if not text:
                    self.logger.warning(f"反馈ID {feedback['id']} 文本为空")
                    continue
                
                # 向量化
                vector = self.vectorize_text(text)
                
                # 更新数据库
                db_manager.update_feedback_vector(feedback["id"], vector)
                
            except Exception as e:
                self.logger.exception(f"反馈ID {feedback['id']} 向量化失败: {str(e)}")
                # 继续处理其他反馈
        
        self.logger.info("批量向量化完成")
    
    def calculate_similarity(self, vector1: List[float], vector2: List[float]) -> float:
        """
        计算两个向量的余弦相似度
        
        Args:
            vector1: 第一个向量
            vector2: 第二个向量
            
        Returns:
            余弦相似度值 (0-1)
        """
        try:
            # 转换为 numpy 数组
            vec1 = np.array(vector1)
            vec2 = np.array(vector2)
            
            # 计算余弦相似度
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            # 避免除零错误
            if norm1 < 1e-10 or norm2 < 1e-10:
                return 0.0
            
            similarity = dot_product / (norm1 * norm2)
            
            # 确保相似度在 0-1 范围内
            similarity = max(0.0, min(1.0, similarity))
            
            return similarity
            
        except Exception as e:
            self.logger.exception(f"向量相似度计算失败: {str(e)}")
            return 0.0
    
    def find_similar_feedback(self, query_vector: List[float], db_manager=None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        查找相似的反馈
        
        Args:
            query_vector: 查询向量
            db_manager: 数据库管理器实例
            limit: 返回结果数量限制
            
        Returns:
            相似反馈列表
        """
        if db_manager is None:
            self.logger.error("数据库管理器未提供")
            raise ValueError("数据库管理器未提供")
        
        try:
            # 使用 PostgreSQL 的向量搜索功能
            if db_manager.pg_conn.closed:
                db_manager._reconnect_postgres()
            
            with db_manager.pg_conn.cursor() as cur:
                # 使用向量相似度搜索
                cur.execute("""
                SELECT id, feedback_text, user_region, feedback_time, 
                       1 - (feedback_vector <=> %s) as similarity
                FROM t_customer_feedback
                WHERE feedback_vector IS NOT NULL
                ORDER BY feedback_vector <=> %s
                LIMIT %s
                """, (query_vector, query_vector, limit))
                
                rows = cur.fetchall()
                
                # 转换为字典列表
                similar_feedback = []
                for row in rows:
                    similar_feedback.append({
                        "id": row[0],
                        "feedback_text": row[1],
                        "user_region": row[2],
                        "feedback_time": row[3].strftime("%Y-%m-%d %H:%M:%S") if row[3] else None,
                        "similarity": float(row[4])
                    })
                
                return similar_feedback
                
        except Exception as e:
            self.logger.exception(f"相似反馈查找失败: {str(e)}")
            return []
    
    def batch_vectorize_texts(self, texts: List[str]) -> List[List[float]]:
        """
        批量向量化文本列表
        
        Args:
            texts: 文本列表
            
        Returns:
            向量列表
        """
        self.logger.info(f"批量向量化{len(texts)}条文本")
        
        vectors = []
        for text in texts:
            try:
                vector = self.vectorize_text(text)
                vectors.append(vector)
            except Exception as e:
                self.logger.exception(f"文本向量化失败: {str(e)}")
                # 添加零向量作为 fallback
                vectors.append([0.0] * self.vector_dimension)
        
        return vectors