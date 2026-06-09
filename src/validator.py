"""
验证模块
"""
from typing import Dict, List, Tuple
import logging

from config import REQUIRED_FIELDS, VALIDATION_RULES

logger = logging.getLogger(__name__)


class Validator:
    """信息验证器"""
    
    def __init__(self):
        self.required_fields = REQUIRED_FIELDS
        self.validation_rules = VALIDATION_RULES
    
    def validate(self, extracted_info: Dict) -> Tuple[bool, List[str]]:
        """
        验证提取的信息是否合规
        
        Args:
            extracted_info: 提取的信息字典
            
        Returns:
            (是否合规, 不合规原因列表)
        """
        is_valid = True
        reasons = []
        
        # 检查必填字段
        for field in self.required_fields:
            value = extracted_info.get(field)
            
            if value is None:
                is_valid = False
                reasons.append(f"缺少必填字段: {field}")
                continue
            
            # 特殊验证逻辑
            if field == "price":
                if not isinstance(value, (int, float)) or value <= 0:
                    is_valid = False
                    reasons.append(f"价格无效: {value}")
        
        # 检查订单号格式
        order_number = extracted_info.get("order_number")
        if order_number:
            if len(order_number) < 6:
                is_valid = False
                reasons.append(f"订单号格式不正确: {order_number}")
        
        # 检查价格范围
        price = extracted_info.get("price")
        if price:
            min_val = self.validation_rules["price"]["min_value"]
            max_val = self.validation_rules["price"]["max_value"]
            if price < min_val or price > max_val:
                is_valid = False
                reasons.append(f"价格超出合理范围: {price} (范围: {min_val}-{max_val})")
        
        if is_valid:
            logger.info("✓ 信息验证通过")
        else:
            logger.warning(f"✗ 信息验证失败: {', '.join(reasons)}")
        
        return is_valid, reasons
    
    def get_validation_summary(self, extracted_info: Dict, is_valid: bool, reasons: List[str]) -> Dict:
        """
        生成验证摘要
        
        Args:
            extracted_info: 提取的信息
            is_valid: 是否验证通过
            reasons: 不合规原因
            
        Returns:
            验证摘要字典
        """
        return {
            "is_valid": is_valid,
            "reasons": reasons if not is_valid else [],
            "extracted_data": {
                "order_number": extracted_info.get("order_number"),
                "price": extracted_info.get("price"),
                "flight_number": extracted_info.get("flight_number"),
                "departure_date": extracted_info.get("departure_date"),
            },
            "status": "合规" if is_valid else "不合规"
        }
