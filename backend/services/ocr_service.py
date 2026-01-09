#!/usr/bin/env python3
"""
OCR服务
"""

import os
import base64
import requests
from config import Config

class OCRService:
    """OCR识别服务"""
    
    def __init__(self):
        self.api_key = Config.OCR_API_KEY
        self.secret_key = Config.OCR_SECRET_KEY
        self.api_url = Config.OCR_API_URL
        
    def recognize(self, file_path):
        """识别图片中的文字
        
        Args:
            file_path: 图片文件路径
            
        Returns:
            str: 识别的文字
        """
        if not os.path.exists(file_path):
            raise Exception('文件不存在')
        
        # 检查是否配置了OCR API
        if not self.api_key or not self.secret_key or not self.api_url:
            # 如果没有配置API，返回模拟结果
            return self._mock_recognize(file_path)
        
        # 实际调用OCR API
        return self._call_ocr_api(file_path)
    
    def _call_ocr_api(self, file_path):
        """调用OCR API
        
        Args:
            file_path: 图片文件路径
            
        Returns:
            str: 识别的文字
        """
        try:
            # 读取文件并转换为base64
            with open(file_path, 'rb') as f:
                image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # 构建请求参数
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.api_key}'
            }
            
            data = {
                'image': image_data,
                'language_type': 'CHN_ENG',  # 中英文混合
                'detect_direction': True
            }
            
            # 发送请求
            response = requests.post(self.api_url, headers=headers, json=data)
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            if 'error_code' in result:
                raise Exception(f'OCR API错误: {result.get("error_msg", "未知错误")}')
            
            # 提取文字
            text = ''
            for item in result.get('words_result', []):
                text += item.get('words', '') + '\n'
            
            return text.strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f'OCR API调用失败: {str(e)}')
        except Exception as e:
            raise Exception(f'OCR识别失败: {str(e)}')
    
    def _mock_recognize(self, file_path):
        """模拟OCR识别结果
        
        Args:
            file_path: 图片文件路径
            
        Returns:
            str: 模拟的识别文字
        """
        filename = os.path.basename(file_path)
        return f'''这是模拟的OCR识别结果

{filename}内容：

张三 男 32岁
电话：13800138000
邮箱：zhangsan@example.com

求职意向：Java架构师
工作年限：8年

核心技能：
Java、Spring、微服务、分布式系统、Docker、Kubernetes

工作经历：
2018-01至2025-12 某科技公司 Java架构师
负责公司核心业务系统的架构设计和开发

教育经历：
2009-09至2013-06 某大学 计算机科学与技术 本科

项目经验：
1. 电商平台架构升级项目
2. 微服务架构改造项目

证书：
- PMP
- Oracle Certified Professional Java Programmer
''' 
    
    def recognize_text_from_image_stream(self, image_stream):
        """从图片流中识别文字
        
        Args:
            image_stream: 图片流
            
        Returns:
            str: 识别的文字
        """
        import tempfile
        
        # 保存为临时文件
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
            temp_file.write(image_stream.read())
            temp_file_path = temp_file.name
        
        try:
            # 调用识别方法
            return self.recognize(temp_file_path)
        finally:
            # 删除临时文件
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
