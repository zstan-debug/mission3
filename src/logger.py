"""
日志工具模块
"""
import logging
import sys
from pathlib import Path
from config import LOG_CONFIG


def setup_logger(name: str = "ocr_agent") -> logging.Logger:
    """
    配置并返回logger

    Args:
        name: logger名称

    Returns:
        配置好的logger
    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, LOG_CONFIG["level"]))

    formatter = logging.Formatter(LOG_CONFIG["format"])

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件输出
    log_file = Path(LOG_CONFIG["file"])
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
