"""
批量任务调度模块
"""
import json
from pathlib import Path
from typing import List, Dict
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
import logging

from image_processor import ImageProcessor
from ocr_engine import OCREngine
from parser import InfoParser
from validator import Validator
from config import BATCH_CONFIG, OUTPUT_DIR

logger = logging.getLogger(__name__)


def process_single_image(image_path: Path) -> Dict:
    """
    处理单张图片（用于多进程）
    
    Args:
        image_path: 图片路径
        
    Returns:
        处理结果字典
    """
    result = {
        "image_name": image_path.name,
        "image_path": str(image_path),
        "status": "failed",
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        # 初始化各模块
        processor = ImageProcessor()
        ocr_engine = OCREngine()
        parser = InfoParser()
        validator = Validator()
        
        # 预处理图片
        image = processor.preprocess(image_path)
        if image is None:
            result["error"] = "图片预处理失败"
            return result
        
        # OCR识别
        ocr_results = ocr_engine.recognize(image)
        if not ocr_results:
            result["error"] = "OCR未识别到文本"
            return result
        
        # 信息提取
        extracted_info = parser.parse(ocr_results)
        
        # 验证
        is_valid, reasons = validator.validate(extracted_info)
        
        # 生成验证摘要
        validation_summary = validator.get_validation_summary(extracted_info, is_valid, reasons)
        
        result.update({
            "status": "success",
            "validation": validation_summary,
            "ocr_text_count": len(ocr_results)
        })
        
    except Exception as e:
        result["error"] = str(e)
        logger.error(f"处理图片失败 {image_path.name}: {e}")
    
    return result


class BatchScheduler:
    """批量任务调度器"""
    
    def __init__(self):
        self.max_workers = BATCH_CONFIG["max_workers"]
    
    def collect_images(self, input_dir: Path) -> List[Path]:
        """
        收集待处理的图片
        
        Args:
            input_dir: 输入目录
            
        Returns:
            图片路径列表
        """
        supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        images = []
        
        for ext in supported_formats:
            images.extend(input_dir.glob(f'*{ext}'))
            images.extend(input_dir.glob(f'*{ext.upper()}'))
        
        logger.info(f"找到 {len(images)} 张待处理图片")
        return images
    
    def process_batch(self, input_dir: Path, use_parallel: bool = True) -> List[Dict]:
        """
        批量处理图片
        
        Args:
            input_dir: 输入目录
            use_parallel: 是否使用并行处理
            
        Returns:
            处理结果列表
        """
        images = self.collect_images(input_dir)
        
        if not images:
            logger.warning("未找到待处理图片")
            return []
        
        results = []
        
        if use_parallel and len(images) > 1:
            logger.info(f"使用 {self.max_workers} 个进程并行处理")
            
            with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_image = {executor.submit(process_single_image, img): img for img in images}
                
                for future in as_completed(future_to_image):
                    result = future.result()
                    results.append(result)
                    
                    status_symbol = "✓" if result["status"] == "success" else "✗"
                    logger.info(f"{status_symbol} {result['image_name']}")
        else:
            logger.info("使用单进程处理")
            for image_path in images:
                result = process_single_image(image_path)
                results.append(result)
                
                status_symbol = "✓" if result["status"] == "success" else "✗"
                logger.info(f"{status_symbol} {result['image_name']}")
        
        return results
    
    def save_results(self, results: List[Dict], output_name: str = None):
        """
        保存处理结果
        
        Args:
            results: 处理结果列表
            output_name: 输出文件名（可选）
        """
        if output_name is None:
            output_name = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = OUTPUT_DIR / output_name
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        logger.info(f"结果已保存到: {output_path}")
        
        # 生成统计摘要
        total = len(results)
        success = sum(1 for r in results if r["status"] == "success")
        valid = sum(1 for r in results if r.get("validation", {}).get("is_valid", False))
        
        summary = {
            "总处理数": total,
            "处理成功": success,
            "合规数量": valid,
            "不合规数量": success - valid,
            "处理失败": total - success
        }
        
        logger.info(f"处理统计: {summary}")
        
        return output_path
