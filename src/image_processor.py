"""
图片预处理模块
"""
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from typing import Optional, Tuple
import logging

from config import IMAGE_CONFIG

logger = logging.getLogger(__name__)


class ImageProcessor:
    """图片预处理器"""
    
    def __init__(self):
        self.max_size = IMAGE_CONFIG["max_size"]
    
    def load_image(self, image_path: Path) -> Optional[np.ndarray]:
        """
        加载图片
        
        Args:
            image_path: 图片路径
            
        Returns:
            图片数组，加载失败返回None
        """
        try:
            image = cv2.imread(str(image_path))
            if image is None:
                logger.error(f"无法读取图片: {image_path}")
                return None
            return image
        except Exception as e:
            logger.error(f"加载图片失败 {image_path}: {e}")
            return None
    
    def check_quality(self, image: np.ndarray) -> Tuple[bool, str]:
        """
        检查图片质量
        
        Args:
            image: 图片数组
            
        Returns:
            (是否合格, 不合格原因)
        """
        # 检查图片尺寸
        h, w = image.shape[:2]
        if w < 100 or h < 100:
            return False, "图片尺寸过小"
        
        # 检查模糊度（使用拉普拉斯方差）
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if laplacian_var < 50:
            return False, "图片过于模糊"
        
        return True, ""
    
    def resize_if_needed(self, image: np.ndarray) -> np.ndarray:
        """
        如果图片过大则调整尺寸
        
        Args:
            image: 图片数组
            
        Returns:
            调整后的图片
        """
        h, w = image.shape[:2]
        max_h, max_w = self.max_size
        
        if h <= max_h and w <= max_w:
            return image
        
        # 计算缩放比例
        scale = min(max_w / w, max_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        logger.info(f"图片已调整尺寸: {w}x{h} -> {new_w}x{new_h}")
        
        return resized
    
    def enhance_image(self, image: np.ndarray) -> np.ndarray:
        """
        增强图片（对比度、锐化）
        
        Args:
            image: 图片数组
            
        Returns:
            增强后的图片
        """
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 自适应直方图均衡化
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # 转回BGR
        enhanced_bgr = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)
        
        return enhanced_bgr
    
    def preprocess(self, image_path: Path) -> Optional[np.ndarray]:
        """
        完整预处理流程
        
        Args:
            image_path: 图片路径
            
        Returns:
            预处理后的图片，失败返回None
        """
        # 加载图片
        image = self.load_image(image_path)
        if image is None:
            return None
        
        # 检查质量
        is_valid, reason = self.check_quality(image)
        if not is_valid:
            logger.warning(f"图片质量不合格: {reason}")
            # 不直接返回None，尝试继续处理
        
        # 调整尺寸
        image = self.resize_if_needed(image)
        
        # 增强图片
        image = self.enhance_image(image)
        
        return image
