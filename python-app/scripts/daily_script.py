"""
日常运营阶段执行脚本
"""
import sys
import os
import time
from loguru import logger

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

# 导入应用模块
from app.main import FeedbackAnalysisSystem


def main():
    """主函数"""
    # 配置日志
    logger.remove()
    logger.add(
        sys.stdout,
        level="INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    logger.add(
        "daily_script.log",
        level="INFO",
        rotation="10 MB",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
    )
    
    logger.info("开始执行日常运营脚本...")
    
    try:
        # 初始化系统
        system = FeedbackAnalysisSystem()
        
        # 执行日常运营阶段任务
        start_time = time.time()
        system.run_daily_process()
        end_time = time.time()
        
        logger.success(f"日常运营脚本执行完成，耗时: {end_time - start_time:.2f}秒")
        
    except KeyboardInterrupt:
        logger.info("脚本被用户中断")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"日常运营脚本执行失败: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()