"""
批量打标模块
"""
import os
import re
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
from pydantic import BaseModel, Field


class BatchTagger:
    """批量打标类，用于对反馈数据进行批量打标"""
    
    def __init__(self, db_manager=None, vectorizer=None, coze_api=None):
        """
        初始化批量打标器
        
        Args:
            db_manager: 数据库管理器实例
            vectorizer: 向量化器实例
            coze_api: Coze API实例
        """
        self.logger = logger.bind(module="batch_tagging")
        
        self.db_manager = db_manager
        self.vectorizer = vectorizer
        self.coze_api = coze_api
        
        if self.db_manager is None:
            self.logger.error("数据库管理器未提供")
            raise ValueError("数据库管理器未提供")
        
        if self.vectorizer is None:
            self.logger.error("向量化器未提供")
            raise ValueError("向量化器未提供")
        
        if self.coze_api is None:
            self.logger.error("Coze API未提供")
            raise ValueError("Coze API未提供")
        
        self.logger.info("批量打标器初始化完成")
    
    def generate_tag_rules_full(self):
        """全量生成标签规则"""
        self.logger.info("开始全量生成标签规则")
        
        try:
            # 获取所有反馈数据
            feedback_data = self.db_manager.get_feedback_data([])
            
            if not feedback_data:
                self.logger.warning("没有反馈数据用于生成标签规则")
                return
            
            # 调用Coze API生成标签规则
            tag_rules = self.coze_api.generate_tag_rules(feedback_data)
            
            if not tag_rules:
                self.logger.warning("未生成任何标签规则")
                return
            
            # 存储标签规则
            self.db_manager.store_tag_rules(tag_rules)
            
            self.logger.info(f"成功生成并存储{len(tag_rules)}条标签规则")
            
        except Exception as e:
            self.logger.exception(f"全量生成标签规则失败: {str(e)}")
            raise
    
    def generate_tag_rules_sample(self, sample_ids: List[int]):
        """
        基于样本生成标签规则
        
        Args:
            sample_ids: 样本反馈ID列表
        """
        self.logger.info(f"基于{len(sample_ids)}条样本反馈生成标签规则")
        
        try:
            # 获取样本反馈数据
            sample_data = self.db_manager.get_feedback_data(sample_ids)
            
            if not sample_data:
                self.logger.warning("没有样本数据用于生成标签规则")
                return
            
            # 调用Coze API生成标签规则
            tag_rules = self.coze_api.generate_tag_rules(sample_data)
            
            if not tag_rules:
                self.logger.warning("未生成任何标签规则")
                return
            
            # 存储标签规则
            self.db_manager.store_tag_rules(tag_rules)
            
            self.logger.info(f"成功生成并存储{len(tag_rules)}条标签规则")
            
        except Exception as e:
            self.logger.exception(f"基于样本生成标签规则失败: {str(e)}")
            raise
    
    def keyword_match(self, text: str, keywords: List[str]) -> Tuple[bool, float]:
        """
        关键词匹配
        
        Args:
            text: 待匹配文本
            keywords: 关键词列表
            
        Returns:
            (是否匹配, 匹配分数)
        """
        if not text or not keywords:
            return False, 0.0
        
        # 转换文本为小写
        text_lower = text.lower()
        
        # 计算匹配的关键词数量
        matched_count = 0
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched_count += 1
        
        # 计算匹配分数
        if matched_count == 0:
            return False, 0.0
        
        # 匹配分数 = 匹配的关键词数 / 总关键词数
        score = matched_count / len(keywords)
        
        return True, score
    
    def vector_match(self, feedback_vector: List[float], tag_keywords: List[str]) -> Tuple[bool, float]:
        """
        向量匹配
        
        Args:
            feedback_vector: 反馈向量
            tag_keywords: 标签关键词列表
            
        Returns:
            (是否匹配, 匹配分数)
        """
        if not feedback_vector or not tag_keywords:
            return False, 0.0
        
        # 计算关键词的平均向量
        keyword_vectors = []
        for keyword in tag_keywords:
            try:
                keyword_vector = self.vectorizer.vectorize_text(keyword)
                keyword_vectors.append(keyword_vector)
            except Exception as e:
                self.logger.exception(f"关键词 '{keyword}' 向量化失败: {str(e)}")
                continue
        
        if not keyword_vectors:
            return False, 0.0
        
        # 计算反馈向量与每个关键词向量的相似度
        similarities = []
        for keyword_vector in keyword_vectors:
            similarity = self.vectorizer.calculate_similarity(feedback_vector, keyword_vector)
            similarities.append(similarity)
        
        # 计算平均相似度
        avg_similarity = sum(similarities) / len(similarities)
        
        # 设置阈值
        threshold = 0.6
        
        return avg_similarity >= threshold, avg_similarity
    
    def tag_feedback(self, feedback: Dict[str, Any], tag_rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        对单条反馈进行打标
        
        Args:
            feedback: 反馈数据
            tag_rules: 标签规则列表
            
        Returns:
            打标结果列表
        """
        tagging_results = []
        
        # 获取反馈文本和向量
        feedback_text = feedback.get("feedback_text", "")
        feedback_vector = feedback.get("feedback_vector", [])
        
        if not feedback_text:
            self.logger.warning(f"反馈ID {feedback['id']} 文本为空")
            return tagging_results
        
        # 遍历标签规则
        for tag_rule in tag_rules:
            tag_id = tag_rule["id"]
            tag_name = tag_rule["tag_name"]
            tag_type = tag_rule["tag_type"]
            keywords = tag_rule.get("keywords", [])
            
            if not keywords:
                self.logger.warning(f"标签 '{tag_name}' (ID: {tag_id}) 没有关键词")
                continue
            
            # 执行关键词匹配
            keyword_matched, keyword_score = self.keyword_match(feedback_text, keywords)
            
            # 如果关键词匹配成功，添加结果
            if keyword_matched:
                tagging_results.append({
                    "feedback_id": feedback["id"],
                    "tag_id": tag_id,
                    "match_type": "keyword",
                    "match_score": keyword_score
                })
                continue
            
            # 如果有向量，执行向量匹配
            if feedback_vector and len(feedback_vector) > 0:
                vector_matched, vector_score = self.vector_match(feedback_vector, keywords)
                
                # 如果向量匹配成功，添加结果
                if vector_matched:
                    tagging_results.append({
                        "feedback_id": feedback["id"],
                        "tag_id": tag_id,
                        "match_type": "vector",
                        "match_score": vector_score
                    })
        
        return tagging_results
    
    def perform_batch_tagging(self, feedback_ids: List[int]):
        """
        执行批量打标
        
        Args:
            feedback_ids: 反馈ID列表
        """
        self.logger.info(f"开始对{len(feedback_ids)}条反馈进行批量打标")
        
        try:
            # 获取反馈数据
            feedback_data = self.db_manager.get_feedback_data(feedback_ids)
            
            if not feedback_data:
                self.logger.warning("没有反馈数据用于打标")
                return
            
            # 获取标签规则
            tag_rules = self.db_manager.get_tag_rules()
            
            if not tag_rules:
                self.logger.warning("没有标签规则用于打标")
                return
            
            # 批量打标
            all_tagging_results = []
            for feedback in feedback_data:
                try:
                    # 对单条反馈进行打标
                    tagging_results = self.tag_feedback(feedback, tag_rules)
                    
                    # 添加到总结果
                    all_tagging_results.extend(tagging_results)
                    
                    # 记录日志
                    if tagging_results:
                        tag_names = [tag_rules[tr["tag_id"] - 1]["tag_name"] for tr in tagging_results if tr["tag_id"] <= len(tag_rules)]
                        self.logger.debug(f"反馈ID {feedback['id']} 打标结果: {', '.join(tag_names)}")
                    else:
                        self.logger.debug(f"反馈ID {feedback['id']} 未匹配任何标签")
                        
                except Exception as e:
                    self.logger.exception(f"反馈ID {feedback['id']} 打标失败: {str(e)}")
                    continue
            
            # 存储打标结果
            if all_tagging_results:
                self.db_manager.store_tagging_results(all_tagging_results)
                self.logger.info(f"成功存储{len(all_tagging_results)}条打标结果")
            else:
                self.logger.warning("没有生成任何打标结果")
                
        except Exception as e:
            self.logger.exception(f"批量打标失败: {str(e)}")
            raise