"""
数据库管理模块
"""
import os
import json
import random
from typing import List, Dict, Any, Optional, Tuple
import psycopg2
import mysql.connector
from psycopg2.extras import execute_values
from mysql.connector import Error as MySQLError
from loguru import logger
from pydantic import BaseModel, Field


class DatabaseManager:
    """数据库管理类，负责PostgreSQL和MySQL数据库的交互"""
    
    def __init__(self):
        """初始化数据库连接"""
        self.logger = logger.bind(module="database")
        
        # PostgreSQL配置
        self.pg_config = {
            "host": os.getenv("POSTGRES_HOST", "postgres"),
            "port": int(os.getenv("POSTGRES_PORT", "5432")),
            "database": os.getenv("POSTGRES_DATABASE", "feedback_analysis"),
            "user": os.getenv("POSTGRES_USER", "feedback_user"),
            "password": os.getenv("POSTGRES_PASSWORD", "")
        }
        
        # MySQL配置
        self.mysql_config = {
            "host": os.getenv("MYSQL_HOST", ""),
            "port": int(os.getenv("MYSQL_PORT", "3306")),
            "database": os.getenv("MYSQL_DATABASE", "feedback_analysis"),
            "user": os.getenv("MYSQL_USER", "feedback_user"),
            "password": os.getenv("MYSQL_PASSWORD", "")
        }
        
        # 初始化连接
        self.pg_conn = None
        self.mysql_conn = None
        
        self._connect_postgres()
        self._connect_mysql()
        
        self.logger.info("数据库管理器初始化完成")
    
    def _connect_postgres(self):
        """连接PostgreSQL数据库"""
        try:
            self.pg_conn = psycopg2.connect(**self.pg_config)
            self.logger.info(f"成功连接到PostgreSQL数据库: {self.pg_config['host']}:{self.pg_config['port']}")
        except psycopg2.OperationalError as e:
            self.logger.error(f"无法连接到PostgreSQL数据库: {str(e)}")
            raise
        except Exception as e:
            self.logger.exception(f"PostgreSQL连接失败: {str(e)}")
            raise
    
    def _connect_mysql(self):
        """连接MySQL数据库"""
        try:
            self.mysql_conn = mysql.connector.connect(**self.mysql_config)
            self.logger.info(f"成功连接到MySQL数据库: {self.mysql_config['host']}:{self.mysql_config['port']}")
        except MySQLError as e:
            self.logger.error(f"无法连接到MySQL数据库: {str(e)}")
            # MySQL连接失败不抛出异常，允许系统在没有MySQL的情况下运行
        except Exception as e:
            self.logger.exception(f"MySQL连接失败: {str(e)}")
            # MySQL连接失败不抛出异常，允许系统在没有MySQL的情况下运行
    
    def _reconnect_postgres(self):
        """重新连接PostgreSQL数据库"""
        if self.pg_conn:
            try:
                self.pg_conn.close()
            except:
                pass
        self._connect_postgres()
    
    def _reconnect_mysql(self):
        """重新连接MySQL数据库"""
        if self.mysql_conn:
            try:
                self.mysql_conn.close()
            except:
                pass
        self._connect_mysql()
    
    def store_feedback_data(self, feedback_data: List[Dict[str, Any]]) -> List[int]:
        """
        存储反馈数据到PostgreSQL
        
        Args:
            feedback_data: 反馈数据列表
            
        Returns:
            存储的反馈ID列表
        """
        self.logger.info(f"存储{len(feedback_data)}条反馈数据到PostgreSQL")
        
        try:
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                # 准备插入数据
                data_to_insert = [
                    (
                        feedback["feedback_text"],
                        feedback["user_region"],
                        feedback["feedback_time"]
                    )
                    for feedback in feedback_data
                ]
                
                # 执行批量插入
                execute_values(
                    cur,
                    """
                    INSERT INTO t_customer_feedback (feedback_text, user_region, feedback_time)
                    VALUES %s
                    RETURNING id
                    """,
                    data_to_insert
                )
                
                # 获取插入的ID
                feedback_ids = [row[0] for row in cur.fetchall()]
                
                self.pg_conn.commit()
                self.logger.info(f"成功存储{len(feedback_ids)}条反馈数据")
                
                return feedback_ids
                
        except Exception as e:
            self.pg_conn.rollback()
            self.logger.exception(f"存储反馈数据失败: {str(e)}")
            raise
    
    def update_feedback_vector(self, feedback_id: int, vector: List[float]):
        """
        更新反馈数据的向量
        
        Args:
            feedback_id: 反馈ID
            vector: 向量数据
        """
        try:
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE t_customer_feedback
                    SET feedback_vector = %s
                    WHERE id = %s
                    """,
                    (vector, feedback_id)
                )
                
                self.pg_conn.commit()
                
        except Exception as e:
            self.pg_conn.rollback()
            self.logger.exception(f"更新反馈向量失败 (ID: {feedback_id}): {str(e)}")
            raise
    
    def get_feedback_data(self, feedback_ids: List[int]) -> List[Dict[str, Any]]:
        """
        获取反馈数据
        
        Args:
            feedback_ids: 反馈ID列表
            
        Returns:
            反馈数据列表
        """
        if not feedback_ids:
            return []
            
        try:
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                # 使用IN子句查询多个ID
                placeholders = ','.join(['%s'] * len(feedback_ids))
                query = f"""
                SELECT id, feedback_text, user_region, feedback_time, feedback_vector
                FROM t_customer_feedback
                WHERE id IN ({placeholders})
                """
                
                cur.execute(query, feedback_ids)
                rows = cur.fetchall()
                
                # 转换为字典列表
                feedback_data = []
                for row in rows:
                    feedback_data.append({
                        "id": row[0],
                        "feedback_text": row[1],
                        "user_region": row[2],
                        "feedback_time": row[3].strftime("%Y-%m-%d %H:%M:%S") if row[3] else None,
                        "feedback_vector": row[4]
                    })
                
                return feedback_data
                
        except Exception as e:
            self.logger.exception(f"获取反馈数据失败: {str(e)}")
            raise
    
    def get_feedback_sample(self, feedback_ids: List[int], sample_rate: float) -> List[int]:
        """
        获取反馈数据样本
        
        Args:
            feedback_ids: 反馈ID列表
            sample_rate: 抽样比例
            
        Returns:
            抽样的反馈ID列表
        """
        sample_size = max(1, int(len(feedback_ids) * sample_rate))
        sample_ids = random.sample(feedback_ids, sample_size)
        
        self.logger.info(f"从{len(feedback_ids)}条反馈中抽样{len(sample_ids)}条")
        return sample_ids
    
    def store_tag_rules(self, tag_rules: List[Dict[str, Any]]) -> List[int]:
        """
        存储标签规则到PostgreSQL和MySQL
        
        Args:
            tag_rules: 标签规则列表
            
        Returns:
            存储的标签规则ID列表
        """
        self.logger.info(f"存储{len(tag_rules)}条标签规则")
        
        pg_tag_ids = []
        
        try:
            # 存储到PostgreSQL
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                # 准备插入数据
                data_to_insert = [
                    (
                        rule["tag_name"],
                        rule["tag_type"],
                        rule["keywords"]
                    )
                    for rule in tag_rules
                ]
                
                # 执行批量插入
                execute_values(
                    cur,
                    """
                    INSERT INTO t_tag_rule_pg (tag_name, tag_type, keywords)
                    VALUES %s
                    RETURNING id
                    """,
                    data_to_insert
                )
                
                # 获取插入的ID
                pg_tag_ids = [row[0] for row in cur.fetchall()]
                
                self.pg_conn.commit()
                self.logger.info(f"成功存储{len(pg_tag_ids)}条标签规则到PostgreSQL")
                
            # 存储到MySQL（如果可用）
            if self.mysql_conn and self.mysql_conn.is_connected():
                with self.mysql_conn.cursor() as cur:
                    # 检查表是否存在，如果不存在则创建
                    cur.execute("""
                    CREATE TABLE IF NOT EXISTS t_tag_rule (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        tag_name VARCHAR(100) NOT NULL,
                        tag_type VARCHAR(20) NOT NULL,
                        keywords TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """)
                    
                    # 准备插入数据
                    for i, rule in enumerate(tag_rules):
                        cur.execute(
                            """
                            INSERT INTO t_tag_rule (tag_name, tag_type, keywords)
                            VALUES (%s, %s, %s)
                            """,
                            (
                                rule["tag_name"],
                                rule["tag_type"],
                                json.dumps(rule["keywords"])
                            )
                        )
                    
                    self.mysql_conn.commit()
                    self.logger.info(f"成功存储{len(tag_rules)}条标签规则到MySQL")
                    
        except Exception as e:
            if self.pg_conn:
                self.pg_conn.rollback()
            if self.mysql_conn and self.mysql_conn.is_connected():
                self.mysql_conn.rollback()
            self.logger.exception(f"存储标签规则失败: {str(e)}")
            raise
        
        return pg_tag_ids
    
    def get_tag_rules(self) -> List[Dict[str, Any]]:
        """
        获取所有标签规则
        
        Returns:
            标签规则列表
        """
        try:
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                cur.execute("""
                SELECT id, tag_name, tag_type, keywords
                FROM t_tag_rule_pg
                """)
                
                rows = cur.fetchall()
                
                # 转换为字典列表
                tag_rules = []
                for row in rows:
                    tag_rules.append({
                        "id": row[0],
                        "tag_name": row[1],
                        "tag_type": row[2],
                        "keywords": row[3]
                    })
                
                return tag_rules
                
        except Exception as e:
            self.logger.exception(f"获取标签规则失败: {str(e)}")
            raise
    
    def store_tagging_results(self, tagging_results: List[Dict[str, Any]]):
        """
        存储打标结果到PostgreSQL和MySQL
        
        Args:
            tagging_results: 打标结果列表
        """
        self.logger.info(f"存储{len(tagging_results)}条打标结果")
        
        try:
            # 存储到PostgreSQL
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                # 准备插入数据
                data_to_insert = [
                    (
                        result["feedback_id"],
                        result["tag_id"],
                        result["match_type"],
                        result["match_score"]
                    )
                    for result in tagging_results
                ]
                
                # 执行批量插入
                execute_values(
                    cur,
                    """
                    INSERT INTO t_feedback_tag_pg (feedback_id, tag_id, match_type, match_score)
                    VALUES %s
                    """,
                    data_to_insert
                )
                
                self.pg_conn.commit()
                self.logger.info(f"成功存储{len(tagging_results)}条打标结果到PostgreSQL")
                
            # 存储到MySQL（如果可用）
            if self.mysql_conn and self.mysql_conn.is_connected():
                with self.mysql_conn.cursor() as cur:
                    # 检查表是否存在，如果不存在则创建
                    cur.execute("""
                    CREATE TABLE IF NOT EXISTS t_feedback_tag (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        feedback_id INT NOT NULL,
                        tag_id INT NOT NULL,
                        match_type VARCHAR(20) NOT NULL,
                        match_score FLOAT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_feedback_tag (feedback_id, tag_id)
                    )
                    """)
                    
                    # 准备插入数据
                    for result in tagging_results:
                        cur.execute(
                            """
                            INSERT INTO t_feedback_tag (feedback_id, tag_id, match_type, match_score)
                            VALUES (%s, %s, %s, %s)
                            """,
                            (
                                result["feedback_id"],
                                result["tag_id"],
                                result["match_type"],
                                result["match_score"]
                            )
                        )
                    
                    self.mysql_conn.commit()
                    self.logger.info(f"成功存储{len(tagging_results)}条打标结果到MySQL")
                    
        except Exception as e:
            if self.pg_conn:
                self.pg_conn.rollback()
            if self.mysql_conn and self.mysql_conn.is_connected():
                self.mysql_conn.rollback()
            self.logger.exception(f"存储打标结果失败: {str(e)}")
            raise
    
    def get_untagged_feedback(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取未打标的反馈数据
        
        Args:
            limit: 返回数量限制
            
        Returns:
            未打标的反馈数据列表
        """
        try:
            if self.pg_conn.closed:
                self._reconnect_postgres()
            
            with self.pg_conn.cursor() as cur:
                cur.execute("""
                SELECT f.id, f.feedback_text, f.user_region, f.feedback_time, f.feedback_vector
                FROM t_customer_feedback f
                LEFT JOIN t_feedback_tag_pg ft ON f.id = ft.feedback_id
                WHERE ft.feedback_id IS NULL
                LIMIT %s
                """, (limit,))
                
                rows = cur.fetchall()
                
                # 转换为字典列表
                feedback_data = []
                for row in rows:
                    feedback_data.append({
                        "id": row[0],
                        "feedback_text": row[1],
                        "user_region": row[2],
                        "feedback_time": row[3].strftime("%Y-%m-%d %H:%M:%S") if row[3] else None,
                        "feedback_vector": row[4]
                    })
                
                return feedback_data
                
        except Exception as e:
            self.logger.exception(f"获取未打标反馈数据失败: {str(e)}")
            raise
    
    def store_statistics(self, statistics_data: Dict[str, Any]):
        """
        存储统计数据到MySQL
        
        Args:
            statistics_data: 统计数据
        """
        if not self.mysql_conn or not self.mysql_conn.is_connected():
            self.logger.warning("MySQL不可用，跳过存储统计数据")
            return
        
        try:
            with self.mysql_conn.cursor() as cur:
                # 检查表是否存在，如果不存在则创建
                cur.execute("""
                CREATE TABLE IF NOT EXISTS t_statistics (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    total_feedback INT NOT NULL,
                    tag_statistics TEXT NOT NULL,
                    region_statistics TEXT NOT NULL,
                    keyword_statistics TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)
                
                # 插入统计数据
                cur.execute(
                    """
                    INSERT INTO t_statistics (total_feedback, tag_statistics, region_statistics, keyword_statistics)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        statistics_data.get("total_feedback", 0),
                        json.dumps(statistics_data.get("tag_statistics", [])),
                        json.dumps(statistics_data.get("region_statistics", [])),
                        json.dumps(statistics_data.get("keyword_statistics", []))
                    )
                )
                
                self.mysql_conn.commit()
                self.logger.info("成功存储统计数据到MySQL")
                
        except Exception as e:
            self.mysql_conn.rollback()
            self.logger.exception(f"存储统计数据失败: {str(e)}")
    
    def close(self):
        """关闭数据库连接"""
        if self.pg_conn:
            try:
                self.pg_conn.close()
                self.logger.info("PostgreSQL连接已关闭")
            except:
                pass
        
        if self.mysql_conn:
            try:
                self.mysql_conn.close()
                self.logger.info("MySQL连接已关闭")
            except:
                pass
    
    def __del__(self):
        """析构函数，关闭数据库连接"""
        self.close()