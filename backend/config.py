#!/usr/bin/env python3
"""
系统配置文件
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """基础配置类"""
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:password@localhost:3306/resume_screening')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # 安全配置
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = 3600 * 24  # 24小时
    
    # 文件上传配置
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', './uploads')
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 单个文件最大20MB
    ALLOWED_EXTENSIONS = {
        'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'txt'
    }
    BATCH_UPLOAD_LIMIT = 50  # 单次批量上传上限
    
    # OCR配置
    OCR_API_KEY = os.environ.get('OCR_API_KEY', '')
    OCR_SECRET_KEY = os.environ.get('OCR_SECRET_KEY', '')
    OCR_API_URL = os.environ.get('OCR_API_URL', '')
    OCR_RECOGNITION_THRESHOLD = 0.85  # OCR识别准确率要求
    
    # 匹配算法配置
    MATCHING_THRESHOLDS = {
        'A': 0.85,  # A级匹配度
        'B': 0.60,  # B级匹配度
        'C': 0.00   # C级匹配度
    }
    
    MATCHING_WEIGHTS = {
        'job_intention': 0.05,   # 求职意向权重
        'experience': 0.25,       # 工作经验权重
        'hard_skills': 0.40,      # 硬技能权重
        'education': 0.15,        # 教育背景权重
        'project_experience': 0.15 # 项目经验权重
    }
    
    # 去重配置
    DUPLICATE_CHECK_RULES = {
        'strict': ['name', 'phone'],  # 严格去重：姓名+手机号
        'loose': ['name', 'email']    # 宽松去重：姓名+邮箱
    }
    
    # 系统配置
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    PORT = int(os.environ.get('PORT', 5000))
    
    # 日志配置
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'app.log')
    
    # 备份配置
    BACKUP_PATH = os.environ.get('BACKUP_PATH', './backups')
    AUTO_BACKUP_ENABLED = os.environ.get('AUTO_BACKUP_ENABLED', 'False').lower() == 'true'
    AUTO_BACKUP_INTERVAL = int(os.environ.get('AUTO_BACKUP_INTERVAL', 24))  # 小时

# 创建上传目录
if not os.path.exists(Config.UPLOAD_FOLDER):
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# 创建备份目录
if not os.path.exists(Config.BACKUP_PATH):
    os.makedirs(Config.BACKUP_PATH, exist_ok=True)
