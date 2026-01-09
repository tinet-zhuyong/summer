#!/usr/bin/env python3
"""
用户模型
"""

from utils.database import db, BaseModel
from werkzeug.security import generate_password_hash, check_password_hash
from enum import Enum

class UserRole(Enum):
    """用户角色枚举"""
    HR = 'hr'        # 普通HR
    ADMIN = 'admin'  # 管理员

class User(BaseModel):
    """用户表"""
    __tablename__ = 'user'
    
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password_hash = db.Column(db.String(255), nullable=False, comment='密码哈希')
    email = db.Column(db.String(100), unique=True, nullable=False, comment='邮箱')
    phone = db.Column(db.String(20), nullable=True, comment='手机号')
    real_name = db.Column(db.String(50), nullable=True, comment='真实姓名')
    role = db.Column(db.Enum(UserRole), default=UserRole.HR, nullable=False, comment='用户角色')
    is_active = db.Column(db.Boolean, default=True, nullable=False, comment='是否激活')
    last_login_time = db.Column(db.DateTime, nullable=True, comment='最后登录时间')
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'real_name': self.real_name,
            'role': self.role.value,
            'is_active': self.is_active,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'last_login_time': self.last_login_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_login_time else None
        }
