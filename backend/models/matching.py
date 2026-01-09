#!/usr/bin/env python3
"""
匹配结果模型
"""

from utils.database import db, BaseModel
from enum import Enum
import json

class MatchGrade(Enum):
    """匹配等级枚举"""
    A = 'A'  # 优先推荐面试(≥85%)
    B = 'B'  # 可推进面试(60%-84%)
    C = 'C'  # 不推进面试(<60%)

class MatchingResult(BaseModel):
    """匹配结果表"""
    __tablename__ = 'matching_result'
    
    # 外键
    resume_id = db.Column(db.Integer, db.ForeignKey('resume.id'), nullable=False, comment='简历ID')
    jd_id = db.Column(db.Integer, db.ForeignKey('jd.id'), nullable=False, comment='JD ID')
    
    # 匹配信息
    match_score = db.Column(db.Float, nullable=False, comment='匹配度分数(0-1)')
    grade = db.Column(db.Enum(MatchGrade), nullable=False, comment='匹配等级')
    match_details = db.Column(db.Text, nullable=True, comment='匹配详情(JSON)')
    match_reason = db.Column(db.Text, nullable=True, comment='匹配原因')
    match_time = db.Column(db.DateTime, default=db.func.now(), nullable=False, comment='匹配时间')
    
    # 手动调整信息
    is_manual_grade = db.Column(db.Boolean, default=False, nullable=False, comment='是否手动调整等级')
    manual_grade_reason = db.Column(db.Text, nullable=True, comment='手动调整原因')
    manual_grade_time = db.Column(db.DateTime, nullable=True, comment='手动调整时间')
    manual_grade_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, comment='手动调整用户ID')
    
    # 关系
    resume = db.relationship('Resume', backref=db.backref('matching_results', lazy=True))
    jd = db.relationship('JD', backref=db.backref('matching_results', lazy=True))
    manual_grade_user = db.relationship('User', foreign_keys=[manual_grade_user_id])
    
    def get_match_details(self):
        """获取匹配详情字典"""
        if self.match_details:
            return json.loads(self.match_details)
        return {}
    
    def set_match_details(self, data):
        """设置匹配详情"""
        self.match_details = json.dumps(data, ensure_ascii=False)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'resume_id': self.resume_id,
            'jd_id': self.jd_id,
            'match_score': self.match_score,
            'grade': self.grade.value,
            'match_details': self.get_match_details(),
            'match_reason': self.match_reason,
            'match_time': self.match_time.strftime('%Y-%m-%d %H:%M:%S'),
            'is_manual_grade': self.is_manual_grade,
            'manual_grade_reason': self.manual_grade_reason,
            'manual_grade_time': self.manual_grade_time.strftime('%Y-%m-%d %H:%M:%S') if self.manual_grade_time else None,
            'manual_grade_user_id': self.manual_grade_user_id,
            'resume': {
                'id': self.resume.id,
                'filename': self.resume.filename,
                'file_path': self.resume.file_path,
                'file_format': self.resume.file_format,
                'parse_result': self.resume.get_parse_result()
            },
            'jd': {
                'id': self.jd.id,
                'title': self.jd.title,
                'department': self.jd.department,
                'location': self.jd.location,
                'status': self.jd.status.value
            }
        }
