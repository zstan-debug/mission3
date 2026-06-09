"""
OCR引擎模块
"""
import numpy as np
from paddleocr import PaddleOCR
from typing import List, Dict, Optional
import logging

from config import OCR_CONFIG, IMAGE_CONFIG

logger = logging.getLogger(__name__)


class OCREngine:
    """OCR识别引擎"""
    
    def __init__(self):
        """初始化PaddleOCR"""
        logger.info("正在初始化PaddleOCR...")
        self.ocr = PaddleOCR(
            use_gpu=OCR_CONFIG["use_gpu"],
            lang=OCR_CONFIG["lang"],
            det_db_thresh=OCR_CONFIG["det_db_thresh"],
            det_db_box_thresh=OCR_CONFIG["det_db_box_thresh"],
            rec_batch_num=OCR_CONFIG["rec_batch_num"],
            use_angle_cls=OCR_CONFIG["use_angle_cls"],
            show_log=OCR_CONFIG["show_log"]
        )
        logger.info("PaddleOCR初始化完成")
        
        self.min_confidence = IMAGE_CONFIG["min_confidence"]
    
    def recognize(self, image: np.ndarray) -> List[Dict]:
        """
        识别图片中的文本
        
        Args:
            image: 图片数组
            
        Returns:
            识别结果列表，每项包含：
            {
                "text": 识别的文本,
                "confidence": 置信度,
                "box": 文本框坐标
            }
        """
        try:
            result = self.ocr.ocr(image, cls=OCR_CONFIG["use_angle_cls"])
            
            if not result or not result[0]:
                logger.warning("OCR未识别到任何文本")
                return []
            
            parsed_results = []
            for line in result[0]:
                box = line[0]
                text_info = line[1]
                text = text_info[0]
                confidence = text_info[1]
                
                # 过滤低置信度结果
                if confidence < self.min_confidence:
                    continue
                
                parsed_results.append({
                    "text": text.strip(),
                    "confidence": round(confidence, 3),
                    "box": box
                })
            
            logger.info(f"OCR识别到 {len(parsed_results)} 个文本块")
            return parsed_results
            
        except Exception as e:
            logger.error(f"OCR识别失败: {e}")
            return []
    
    def get_full_text(self, ocr_results: List[Dict]) -> str:
        """
        获取完整文本（按位置排序）
        
        Args:
            ocr_results: OCR识别结果
            
        Returns:
            拼接的完整文本
        """
        # 按y坐标（从上到下）排序
        sorted_results = sorted(ocr_results, key=lambda x: x["box"][0][1])
        
        full_text = " ".join([item["text"] for item in sorted_results])
        return full_text
