#!/usr/bin/env python3
"""
JD(职位描述)模型
"""

from utils.database import db, BaseModel
from enum import Enum
import json

class JDStatus(Enum):
    """JD状态枚举"""
    PENDING = 'pending'  # 待招聘
    ACTIVE = 'active'    # 招聘中
    CLOSED = 'closed'    # 已关闭

class JD(BaseModel):
    """职位描述表"""
    __tablename__ = 'jd'
    
    title = db.Column(db.String(100), nullable=False, comment='岗位名称')
    department = db.Column(db.String(50), nullable=False, comment='所属部门')
    responsibilities = db.Column(db.Text, nullable=True, comment='岗位职责')
    requirements = db.Column(db.Text, nullable=True, comment='任职要求')
    report_to = db.Column(db.String(50), nullable=True, comment='汇报对象')
    salary_range = db.Column(db.String(50), nullable=True, comment='薪资范围')
    location = db.Column(db.String(100), nullable=False, comment='工作地点')
    hiring_count = db.Column(db.Integer, default=1, nullable=False, comment='招聘人数')
    status = db.Column(db.Enum(JDStatus), default=JDStatus.PENDING, nullable=False, comment='状态')
    is_default = db.Column(db.Boolean, default=False, nullable=False, comment='是否默认JD')
    description = db.Column(db.Text, nullable=True, comment='职位描述')
    keywords = db.Column(db.Text, nullable=True, comment='核心关键词(JSON)')
    
    # 外键
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, comment='创建用户ID')
    
    # 关系
    user = db.relationship('User', backref=db.backref('jds', lazy=True))
    
    def get_requirements(self):
        """获取任职要求字典"""
        if self.requirements:
            return json.loads(self.requirements)
        return {}
    
    def set_requirements(self, data):
        """设置任职要求"""
        self.requirements = json.dumps(data, ensure_ascii=False)
    
    def get_keywords(self):
        """获取核心关键词列表"""
        if self.keywords:
            return json.loads(self.keywords)
        return []
    
    def set_keywords(self, data):
        """设置核心关键词"""
        self.keywords = json.dumps(data, ensure_ascii=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'department': self.department,
            'responsibilities': self.responsibilities,
            'requirements': self.get_requirements(),
            'report_to': self.report_to,
            'salary_range': self.salary_range,
            'location': self.location,
            'hiring_count': self.hiring_count,
            'status': self.status.value,
            'is_default': self.is_default,
            'description': self.description,
            'keywords': self.get_keywords(),
            'user_id': self.user_id,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
