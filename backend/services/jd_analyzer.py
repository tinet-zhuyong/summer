#!/usr/bin/env python3
"""
JD分析服务
"""

import re
from config import Config

class JDAnalyzer:
    """JD分析器"""
    
    def analyze(self, jd_text):
        """分析JD文本，提取关键信息
        
        Args:
            jd_text: JD文本内容
            
        Returns:
            dict: 分析结果
        """
        jd_info = {
            'title': self._extract_title(jd_text),
            'department': self._extract_department(jd_text),
            'responsibilities': self._extract_responsibilities(jd_text),
            'requirements': self._extract_requirements(jd_text),
            'report_to': self._extract_report_to(jd_text),
            'salary_range': self._extract_salary_range(jd_text),
            'location': self._extract_location(jd_text),
            'hiring_count': self._extract_hiring_count(jd_text),
            'keywords': self._extract_keywords(jd_text)
        }
        
        return jd_info
    
    def _extract_title(self, text):
        """提取岗位名称
        
        Args:
            text: JD文本
            
        Returns:
            str: 岗位名称
        """
        # 常见的岗位名称模式
        title_patterns = [
            r'(?:职位名称|岗位名称)[:：]?\s*([^\n]+)',
            r'(Java|Python|前端|后端|全栈|架构师|开发工程师|产品经理|UI设计师|运维工程师)[^\n]*'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ''
    
    def _extract_department(self, text):
        """提取所属部门
        
        Args:
            text: JD文本
            
        Returns:
            str: 所属部门
        """
        dept_pattern = r'(?:所属部门|部门)[:：]?\s*([^\n]+)'
        match = re.search(dept_pattern, text)
        if match:
            return match.group(1).strip()
        return ''
    
    def _extract_responsibilities(self, text):
        """提取岗位职责
        
        Args:
            text: JD文本
            
        Returns:
            str: 岗位职责
        """
        # 提取职责部分
        responsibility_patterns = [
            r'(?:岗位职责|工作内容|主要职责|职位职责)[:：]?\s*([\s\S]*?)(?:任职要求|岗位要求|工作要求|招聘要求|职位要求|条件要求)'
        ]
        
        for pattern in responsibility_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ''
    
    def _extract_requirements(self, text):
        """提取任职要求
        
        Args:
            text: JD文本
            
        Returns:
            dict: 任职要求
        """
        # 提取要求部分
        requirements_patterns = [
            r'(?:任职要求|岗位要求|工作要求|招聘要求|职位要求|条件要求)[:：]?\s*([\s\S]*)'
        ]
        
        for pattern in requirements_patterns:
            match = re.search(pattern, text)
            if match:
                requirements_text = match.group(1).strip()
                # 解析具体要求
                return self._parse_requirements(requirements_text)
        
        return {}
    
    def _parse_requirements(self, text):
        """解析具体的任职要求
        
        Args:
            text: 要求文本
            
        Returns:
            dict: 解析后的要求
        """
        requirements = {
            'education': self._extract_education_requirement(text),
            'experience': self._extract_experience_requirement(text),
            'skills': self._extract_skill_requirements(text),
            'language': self._extract_language_requirement(text)
        }
        
        return requirements
    
    def _extract_education_requirement(self, text):
        """提取学历要求
        
        Args:
            text: 要求文本
            
        Returns:
            str: 学历要求
        """
        education_patterns = [
            r'(本科|硕士|博士|大专|专科|学历)\s*(以上|及以上|以下|及以下)?'
        ]
        
        for pattern in education_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
        
        return ''
    
    def _extract_experience_requirement(self, text):
        """提取工作经验要求
        
        Args:
            text: 要求文本
            
        Returns:
            str: 工作经验要求
        """
        experience_patterns = [
            r'(\d+)年(?:以上|及以上|以下|及以下)?\s*(工作|开发|经验)?',
            r'(应届毕业生|实习生|无经验要求)'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
        
        return ''
    
    def _extract_skill_requirements(self, text):
        """提取技能要求
        
        Args:
            text: 要求文本
            
        Returns:
            list: 技能要求列表
        """
        skills = []
        
        # 常见技能列表
        common_skills = ['Python', 'Java', 'JavaScript', 'SQL', 'HTML', 'CSS', 
                        'React', 'Vue', 'Flask', 'Django', 'Spring', 'Git', 
                        'Linux', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 
                        'Docker', 'Kubernetes', 'AWS', 'Azure', '微服务', 
                        '分布式系统', '大数据', '机器学习', '人工智能']
        
        for skill in common_skills:
            if skill in text:
                skills.append(skill)
        
        return skills
    
    def _extract_language_requirement(self, text):
        """提取语言要求
        
        Args:
            text: 要求文本
            
        Returns:
            str: 语言要求
        """
        language_patterns = [
            r'(英语|日语|韩语|德语|法语)\s*(四级|六级|CET4|CET6|托福|雅思|熟练|流利)?'
        ]
        
        for pattern in language_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0).strip()
        
        return ''
    
    def _extract_report_to(self, text):
        """提取汇报对象
        
        Args:
            text: JD文本
            
        Returns:
            str: 汇报对象
        """
        report_pattern = r'(?:汇报对象|直接上级|上级)[:：]?\s*([^\n]+)'
        match = re.search(report_pattern, text)
        if match:
            return match.group(1).strip()
        return ''
    
    def _extract_salary_range(self, text):
        """提取薪资范围
        
        Args:
            text: JD文本
            
        Returns:
            str: 薪资范围
        """
        salary_patterns = [
            r'(?:薪资|薪酬|待遇)[:：]?\s*([^\n]+)',
            r'(\d+[kK]?[-~至]\d+[kK]?)'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ''
    
    def _extract_location(self, text):
        """提取工作地点
        
        Args:
            text: JD文本
            
        Returns:
            str: 工作地点
        """
        location_patterns = [
            r'(?:工作地点|地点|上班地址)[:：]?\s*([^\n]+)',
            r'([\u4e00-\u9fa5]+市)[^\n]*'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return ''
    
    def _extract_hiring_count(self, text):
        """提取招聘人数
        
        Args:
            text: JD文本
            
        Returns:
            int: 招聘人数
        """
        hiring_pattern = r'(?:招聘人数|人数)[:：]?\s*(\d+)人'
        match = re.search(hiring_pattern, text)
        if match:
            return int(match.group(1))
        return 1
    
    def _extract_keywords(self, text):
        """提取核心关键词
        
        Args:
            text: JD文本
            
        Returns:
            list: 关键词列表
        """
        # 提取职位相关的关键词
        keywords = []
        
        # 提取岗位名称作为关键词
        title = self._extract_title(text)
        if title:
            keywords.append(title)
        
        # 提取技能要求作为关键词
        requirements = self._extract_requirements(text)
        keywords.extend(requirements.get('skills', []))
        
        # 提取学历和经验要求
        education = requirements.get('education', '')
        if education:
            keywords.append(education)
            
        experience = requirements.get('experience', '')
        if experience:
            keywords.append(experience)
        
        # 去重
        keywords = list(set(keywords))
        
        return keywords
