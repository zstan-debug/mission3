"""
信息提取模块
"""
import re
from typing import Dict, List, Optional
import logging

from config import REQUIRED_FIELDS, OPTIONAL_FIELDS, VALIDATION_RULES

logger = logging.getLogger(__name__)


class InfoParser:
    """信息提取解析器"""
    
    def __init__(self):
        self.required_fields = REQUIRED_FIELDS
        self.optional_fields = OPTIONAL_FIELDS
        self.validation_rules = VALIDATION_RULES
    
    def extract_order_number(self, text: str, ocr_results: List[Dict]) -> Optional[str]:
        """
        提取订单号
        
        Args:
            text: 完整文本
            ocr_results: OCR识别结果
            
        Returns:
            订单号，未找到返回None
        """
        pattern = self.validation_rules["order_number"]["pattern"]
        
        # 查找关键词附近的订单号
        keywords = ["订单号", "订单编号", "Order", "Order No", "订单"]
        
        for result in ocr_results:
            result_text = result["text"]
            
            # 检查是否包含关键词
            if any(keyword in result_text for keyword in keywords):
                # 在当前行及附近行查找订单号
                matches = re.findall(pattern, result_text)
                if matches:
                    return matches[0]
        
        # 如果关键词查找失败，尝试全文匹配
        matches = re.findall(pattern, text)
        if matches:
            # 返回第一个符合格式的
            return matches[0]
        
        return None
    
    def extract_price(self, text: str, ocr_results: List[Dict]) -> Optional[float]:
        """
        提取价格信息
        
        Args:
            text: 完整文本
            ocr_results: OCR识别结果
            
        Returns:
            价格（浮点数），未找到返回None
        """
        keywords = ["价格", "总价", "金额", "应付", "合计", "Price", "Total", "Amount", "¥", "CNY", "RMB"]
        
        for result in ocr_results:
            result_text = result["text"]
            
            # 检查是否包含关键词
            if any(keyword in result_text for keyword in keywords):
                # 提取数字
                price_match = re.search(r'[\d,]+\.?\d*', result_text)
                if price_match:
                    price_str = price_match.group().replace(',', '')
                    try:
                        price = float(price_str)
                        # 验证价格范围
                        if (price >= self.validation_rules["price"]["min_value"] and 
                            price <= self.validation_rules["price"]["max_value"]):
                            return price
                    except ValueError:
                        continue
        
        # 尝试全文查找（找最大的数字作为价格）
        all_numbers = re.findall(r'[\d,]+\.?\d*', text)
        prices = []
        for num_str in all_numbers:
            try:
                price = float(num_str.replace(',', ''))
                if (price >= self.validation_rules["price"]["min_value"] and 
                    price <= self.validation_rules["price"]["max_value"]):
                    prices.append(price)
            except ValueError:
                continue
        
        if prices:
            return max(prices)
        
        return None
    
    def extract_flight_number(self, text: str, ocr_results: List[Dict]) -> Optional[str]:
        """
        提取航班号
        
        Args:
            text: 完整文本
            ocr_results: OCR识别结果
            
        Returns:
            航班号，未找到返回None
        """
        pattern = self.validation_rules["flight_number"]["pattern"]
        
        keywords = ["航班", "Flight", "航班号"]
        
        for result in ocr_results:
            result_text = result["text"]
            
            if any(keyword in result_text for keyword in keywords):
                matches = re.findall(pattern, result_text)
                if matches:
                    return matches[0]
        
        # 全文匹配
        matches = re.findall(pattern, text)
        if matches:
            return matches[0]
        
        return None
    
    def extract_date(self, text: str) -> Optional[str]:
        """
        提取日期信息
        
        Args:
            text: 完整文本
            
        Returns:
            日期字符串，未找到返回None
        """
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',
            r'\d{4}/\d{2}/\d{2}',
            r'\d{4}\.\d{2}\.\d{2}',
            r'\d{2}-\d{2}-\d{4}',
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        
        return None
    
    def parse(self, ocr_results: List[Dict]) -> Dict:
        """
        解析OCR结果，提取所有信息
        
        Args:
            ocr_results: OCR识别结果
            
        Returns:
            提取的信息字典
        """
        # 获取完整文本
        full_text = " ".join([item["text"] for item in ocr_results])
        
        extracted_info = {
            "order_number": self.extract_order_number(full_text, ocr_results),
            "price": self.extract_price(full_text, ocr_results),
            "flight_number": self.extract_flight_number(full_text, ocr_results),
            "departure_date": self.extract_date(full_text),
            "full_text": full_text,
            "text_blocks": [item["text"] for item in ocr_results]
        }
        
        logger.info(f"信息提取完成: {extracted_info}")
        return extracted_info
