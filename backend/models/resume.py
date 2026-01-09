#!/usr/bin/env python3
"""
简历模型
"""

from utils.database import db, BaseModel
from enum import Enum
import json

class ResumeStatus(Enum):
    """简历状态枚举"""
    PENDING = 'pending'  # 待解析
    SUCCESS = 'success'  # 解析成功
    FAILED = 'failed'    # 解析失败

class Resume(BaseModel):
    """简历表"""
    __tablename__ = 'resume'
    
    filename = db.Column(db.String(255), nullable=False, comment='文件名')
    file_path = db.Column(db.String(255), nullable=False, comment='文件路径')
    file_format = db.Column(db.String(20), nullable=False, comment='文件格式')
    file_size = db.Column(db.Integer, nullable=False, comment='文件大小(字节)')
    status = db.Column(db.Enum(ResumeStatus), default=ResumeStatus.PENDING, nullable=False, comment='解析状态')
    parse_result = db.Column(db.Text, nullable=True, comment='解析结果(JSON)')
    parse_error = db.Column(db.Text, nullable=True, comment='解析错误信息')
    upload_time = db.Column(db.DateTime, default=db.func.now(), nullable=False, comment='上传时间')
    parse_time = db.Column(db.DateTime, nullable=True, comment='解析时间')
    is_duplicate = db.Column(db.Boolean, default=False, comment='是否重复')
    duplicate_resume_id = db.Column(db.Integer, nullable=True, comment='重复的简历ID')
    
    # 外键
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, comment='上传用户ID')
    
    # 关系
    user = db.relationship('User', backref=db.backref('resumes', lazy=True))
    
    def get_parse_result(self):
        """获取解析结果字典"""
        if self.parse_result:
            return json.loads(self.parse_result)
        return {}
    
    def set_parse_result(self, data):
        """设置解析结果"""
        self.parse_result = json.dumps(data, ensure_ascii=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_format': self.file_format,
            'file_size': self.file_size,
            'status': self.status.value,
            'parse_result': self.get_parse_result(),
            'parse_error': self.parse_error,
            'upload_time': self.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
            'parse_time': self.parse_time.strftime('%Y-%m-%d %H:%M:%S') if self.parse_time else None,
            'is_duplicate': self.is_duplicate,
            'duplicate_resume_id': self.duplicate_resume_id,
            'user_id': self.user_id
        }
