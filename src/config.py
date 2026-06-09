"""
项目配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 目录配置
INPUT_DIR = BASE_DIR / "input_images"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# 确保目录存在
INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# OCR配置
OCR_CONFIG = {
    "use_gpu": False,  # 是否使用GPU，如果有CUDA环境可设为True
    "lang": "ch",  # 语言：ch(中英文混合), en(英文)
    "det_db_thresh": 0.3,  # 文本检测阈值
    "det_db_box_thresh": 0.5,  # 文本框检测阈值
    "rec_batch_num": 6,  # 识别批次大小
    "use_angle_cls": True,  # 是否使用方向分类器
    "show_log": False  # 是否显示PaddleOCR日志
}

# 图片预处理配置
IMAGE_CONFIG = {
    "max_size": (4096, 4096),  # 最大图片尺寸
    "min_confidence": 0.6,  # OCR最小置信度
}

# 必须提取的字段（订单关键信息）
REQUIRED_FIELDS = [
    "order_number",  # 订单号
    "price",  # 价格
]

# 可选字段
OPTIONAL_FIELDS = [
    "flight_number",  # 航班号
    "departure_date",  # 出发日期
    "passenger_name",  # 乘客姓名
    "route",  # 航线（出发地-目的地）
]

# 验证规则
VALIDATION_RULES = {
    "order_number": {
        "pattern": r"[A-Z0-9]{6,20}",  # 订单号格式：6-20位字母数字
        "required": True
    },
    "price": {
        "pattern": r"[\d,]+\.?\d*",  # 价格格式：数字，可能包含逗号和小数点
        "required": True,
        "min_value": 0,
        "max_value": 100000  # 最高票价限制
    },
    "flight_number": {
        "pattern": r"[A-Z]{2}\d{3,4}",  # 航班号格式：2个字母+3-4位数字
        "required": False
    }
}

# 批处理配置
BATCH_CONFIG = {
    "max_workers": 4,  # 最大并行处理数
    "batch_size": 10,  # 每批处理的图片数量
}

# 日志配置
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": LOGS_DIR / "ocr_agent.log"
}
