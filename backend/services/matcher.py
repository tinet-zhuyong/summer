#!/usr/bin/env python3
"""
简历与JD匹配服务
"""

from config import Config
import re

class Matcher:
    """简历与JD匹配器"""
    
    def __init__(self):
        self.weights = Config.MATCHING_WEIGHTS
        self.thresholds = Config.MATCHING_THRESHOLDS
    
    def match(self, resume_data, jd_data):
        """匹配简历和JD
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配结果
        """
        # 计算各维度的匹配度
        match_details = {
            'job_intention': self._match_job_intention(resume_data, jd_data),
            'experience': self._match_experience(resume_data, jd_data),
            'hard_skills': self._match_hard_skills(resume_data, jd_data),
            'education': self._match_education(resume_data, jd_data),
            'project_experience': self._match_project_experience(resume_data, jd_data)
        }
        
        # 计算总匹配度
        total_score = 0.0
        for key, weight in self.weights.items():
            total_score += match_details[key]['score'] * weight
        
        # 确定匹配等级
        grade = self._determine_grade(total_score)
        
        # 提取匹配原因
        match_reason = self._generate_match_reason(match_details, total_score, grade)
        
        match_result = {
            'match_score': round(total_score, 2),
            'grade': grade,
            'match_details': match_details,
            'match_reason': match_reason
        }
        
        return match_result
    
    def _match_job_intention(self, resume_data, jd_data):
        """匹配求职意向与岗位名称
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配详情
        """
        job_intention = resume_data.get('job_intention', '').lower()
        jd_title = jd_data.get('title', '').lower()
        
        # 简单的文本匹配
        if jd_title in job_intention or job_intention in jd_title:
            score = 1.0
            reason = '求职意向与岗位名称匹配'
        else:
            score = 0.0
            reason = '求职意向与岗位名称不匹配'
        
        return {'score': score, 'reason': reason}
    
    def _match_experience(self, resume_data, jd_data):
        """匹配工作经验
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配详情
        """
        resume_experience = resume_data.get('experience', '')
        jd_experience = jd_data.get('requirements', {}).get('experience', '')
        
        # 提取年限
        resume_years = self._extract_years(resume_experience)
        jd_years = self._extract_years(jd_experience)
        
        if jd_years == 0:
            # JD没有明确经验要求
            return {'score': 1.0, 'reason': 'JD无明确经验要求'}
        
        if resume_years >= jd_years:
            score = 1.0
            reason = f'工作经验满足要求（{resume_years}年 >= {jd_years}年）'
        else:
            score = resume_years / jd_years if jd_years > 0 else 0.0
            reason = f'工作经验不足（{resume_years}年 < {jd_years}年）'
        
        return {'score': score, 'reason': reason}
    
    def _match_hard_skills(self, resume_data, jd_data):
        """匹配硬技能
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配详情
        """
        resume_skills = resume_data.get('skills', [])
        jd_skills = jd_data.get('requirements', {}).get('skills', [])
        jd_keywords = jd_data.get('keywords', [])
        
        # 合并JD的技能和关键词
        jd_all_skills = list(set(jd_skills + jd_keywords))
        
        if not jd_all_skills:
            # JD没有明确技能要求
            return {'score': 1.0, 'reason': 'JD无明确技能要求'}
        
        # 计算匹配的技能数量
        matched_skills = []
        for skill in resume_skills:
            if skill in jd_all_skills:
                matched_skills.append(skill)
        
        match_count = len(matched_skills)
        total_count = len(jd_all_skills)
        
        score = match_count / total_count if total_count > 0 else 0.0
        
        if matched_skills:
            reason = f'匹配核心技能：{"、".join(matched_skills)}'
        else:
            reason = '未匹配到核心技能'
        
        return {
            'score': score,
            'reason': reason,
            'matched_count': match_count,
            'total_count': total_count,
            'matched_skills': matched_skills
        }
    
    def _match_education(self, resume_data, jd_data):
        """匹配教育背景
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配详情
        """
        resume_education = resume_data.get('education', [])
        jd_education = jd_data.get('requirements', {}).get('education', '')
        
        if not jd_education:
            # JD没有明确学历要求
            return {'score': 1.0, 'reason': 'JD无明确学历要求'}
        
        # 学历等级映射
        education_levels = {
            '大专': 1,
            '专科': 1,
            '本科': 2,
            '硕士': 3,
            '博士': 4
        }
        
        # 获取简历最高学历
        resume_highest = 0
        for edu in resume_education:
            for level_name, level in education_levels.items():
                if level_name in edu.get('school', '') or level_name in edu.get('major', ''):
                    if level > resume_highest:
                        resume_highest = level
        
        # 获取JD要求学历
        jd_required = 0
        for level_name, level in education_levels.items():
            if level_name in jd_education:
                if level > jd_required:
                    jd_required = level
        
        if resume_highest >= jd_required:
            score = 1.0
            reason = '学历满足要求'
        else:
            score = 0.0
            reason = '学历不满足要求'
        
        return {'score': score, 'reason': reason}
    
    def _match_project_experience(self, resume_data, jd_data):
        """匹配项目经验
        
        Args:
            resume_data: 简历解析结果
            jd_data: JD分析结果
            
        Returns:
            dict: 匹配详情
        """
        resume_projects = resume_data.get('project_experience', [])
        jd_keywords = jd_data.get('keywords', [])
        
        if not jd_keywords:
            # JD没有明确关键词
            return {'score': 1.0, 'reason': 'JD无明确项目要求'}
        
        if not resume_projects:
            # 简历没有项目经验
            return {'score': 0.0, 'reason': '简历无项目经验'}
        
        # 简单的关键词匹配
        project_text = ' '.join([p.get('name', '') for p in resume_projects])
        matched_keywords = []
        
        for keyword in jd_keywords:
            if keyword in project_text:
                matched_keywords.append(keyword)
        
        match_count = len(matched_keywords)
        total_count = len(jd_keywords)
        
        score = match_count / total_count if total_count > 0 else 0.0
        
        if matched_keywords:
            reason = f'项目经验匹配关键词：{"、".join(matched_keywords)}'
        else:
            reason = '项目经验未匹配到JD关键词'
        
        return {
            'score': score,
            'reason': reason,
            'matched_count': match_count,
            'total_count': total_count
        }
    
    def _extract_years(self, text):
        """从文本中提取年限
        
        Args:
            text: 包含年限的文本
            
        Returns:
            int: 提取的年限
        """
        match = re.search(r'(\d+)年', text)
        if match:
            return int(match.group(1))
        return 0
    
    def _determine_grade(self, score):
        """根据匹配度确定等级
        
        Args:
            score: 总匹配度
            
        Returns:
            str: 匹配等级（A、B、C）
        """
        if score >= self.thresholds['A']:
            return 'A'
        elif score >= self.thresholds['B']:
            return 'B'
        else:
            return 'C'
    
    def _generate_match_reason(self, match_details, total_score, grade):
        """生成匹配原因
        
        Args:
            match_details: 各维度匹配详情
            total_score: 总匹配度
            grade: 匹配等级
            
        Returns:
            str: 匹配原因
        """
        reasons = []
        
        # 添加总匹配度和等级
        reasons.append(f'总匹配度：{total_score * 100:.1f}%，匹配等级：{grade}')
        
        # 添加各维度匹配情况
        for key, detail in match_details.items():
            dimension_name = {
                'job_intention': '求职意向',
                'experience': '工作经验',
                'hard_skills': '硬技能',
                'education': '教育背景',
                'project_experience': '项目经验'
            }.get(key, key)
            reasons.append(f'{dimension_name}：{detail["score"] * 100:.1f}% - {detail["reason"]}')
        
        return '\n'.join(reasons)
    
    def batch_match(self, resume_list, jd_id):
        """
        批量匹配简历和JD
        
        Args:
            resume_list: 简历列表
            jd_id: JD ID
            
        Returns:
            list: 批量匹配结果
        """
        # 实际项目中，这里应该从数据库获取JD数据
        # 简化处理，假设已经获取到JD数据
        from models.jd import JD
        from utils.database import db
        
        jd = JD.query.get(jd_id)
        if not jd:
            raise Exception(f'JD {jd_id} 不存在')
        
        jd_data = jd.get_requirements()
        
        results = []
        for resume in resume_list:
            resume_data = resume.get_parse_result()
            match_result = self.match(resume_data, jd_data)
            results.append({
                'resume_id': resume.id,
                'match_result': match_result
            })
        
        return results
