#!/usr/bin/env python3
"""
文件处理工具
"""

import os
import uuid
from werkzeug.utils import secure_filename
from config import Config

class FileHandler:
    """文件处理类"""
    
    @staticmethod
    def allowed_file(filename):
        """检查文件格式是否允许"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
    
    @staticmethod
    def save_file(file, filename=None, upload_folder=None):
        """保存文件
        
        Args:
            file: 文件对象
            filename: 文件名，None则自动生成
            upload_folder: 上传目录，None则使用配置中的目录
            
        Returns:
            tuple: (保存的文件路径, 文件大小)
        """
        if not upload_folder:
            upload_folder = Config.UPLOAD_FOLDER
            
        if not filename:
            filename = file.filename
            
        # 确保文件名安全
        filename = secure_filename(filename)
        
        # 生成唯一文件名，避免重复
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
        unique_filename = f"{uuid.uuid4()}_{filename}"
        
        # 保存文件
        file_path = os.path.join(upload_folder, unique_filename)
        file.save(file_path)
        
        # 获取文件大小
        file_size = os.path.getsize(file_path)
        
        return file_path, file_size
    
    @staticmethod
    def delete_file(file_path):
        """删除文件
        
        Args:
            file_path: 文件路径
        """
        if os.path.exists(file_path):
            os.remove(file_path)
    
    @staticmethod
    def get_file_extension(filename):
        """获取文件扩展名
        
        Args:
            filename: 文件名
            
        Returns:
            str: 文件扩展名（小写）
        """
        return filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
    
    @staticmethod
    def get_file_info(file_path):
        """获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 文件信息
        """
        if not os.path.exists(file_path):
            return None
        
        return {
            'file_path': file_path,
            'filename': os.path.basename(file_path),
            'file_size': os.path.getsize(file_path),
            'file_extension': FileHandler.get_file_extension(file_path)
        }
    
    @staticmethod
    def is_image_file(filename):
        """检查是否是图片文件
        
        Args:
            filename: 文件名
            
        Returns:
            bool: 是否是图片文件
        """
        image_extensions = {'jpg', 'jpeg', 'png'}
        return FileHandler.get_file_extension(filename) in image_extensions
    
    @staticmethod
    def is_pdf_file(filename):
        """检查是否是PDF文件
        
        Args:
            filename: 文件名
            
        Returns:
            bool: 是否是PDF文件
        """
        return FileHandler.get_file_extension(filename) == 'pdf'
    
    @staticmethod
    def is_word_file(filename):
        """检查是否是Word文件
        
        Args:
            filename: 文件名
            
        Returns:
            bool: 是否是Word文件
        """
        word_extensions = {'doc', 'docx'}
        return FileHandler.get_file_extension(filename) in word_extensions
