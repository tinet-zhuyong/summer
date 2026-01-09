#!/usr/bin/env python3
"""
简历解析服务
"""

import os
import re
from utils.file_handler import FileHandler
from services.ocr_service import OCRService

class ResumeParser:
    """简历解析器"""
    
    def __init__(self):
        self.ocr_service = OCRService()
        
    def parse(self, file_path):
        """解析简历文件
        
        Args:
            file_path: 简历文件路径
            
        Returns:
            dict: 解析结果
        """
        filename = os.path.basename(file_path)
        file_extension = FileHandler.get_file_extension(filename)
        
        # 根据文件格式选择解析方法
        if FileHandler.is_pdf_file(filename):
            text = self._parse_pdf(file_path)
        elif FileHandler.is_word_file(filename):
            text = self._parse_word(file_path)
        elif FileHandler.is_image_file(filename):
            text = self._parse_image(file_path)
        else:
            # 纯文本文件
            text = self._parse_text(file_path)
        
        # 提取信息
        return self._extract_information(text)
    
    def _parse_pdf(self, file_path):
        """解析PDF文件
        
        Args:
            file_path: PDF文件路径
            
        Returns:
            str: 提取的文本
        """
        try:
            import PyPDF2
            text = ''
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ''
            return text
        except ImportError:
            # 如果没有安装PyPDF2，使用OCR
            return self._parse_image(file_path)
        except Exception as e:
            raise Exception(f'PDF解析失败: {str(e)}')
    
    def _parse_word(self, file_path):
        """解析Word文件
        
        Args:
            file_path: Word文件路径
            
        Returns:
            str: 提取的文本
        """
        try:
            import docx
            text = ''
            doc = docx.Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + '\n'
            return text
        except ImportError:
            raise Exception('解析Word文件需要安装python-docx库')
        except Exception as e:
            raise Exception(f'Word解析失败: {str(e)}')
    
    def _parse_image(self, file_path):
        """解析图片文件
        
        Args:
            file_path: 图片文件路径
            
        Returns:
            str: 提取的文本
        """
        try:
            return self.ocr_service.recognize(file_path)
        except Exception as e:
            raise Exception(f'图片OCR解析失败: {str(e)}')
    
    def _parse_text(self, file_path):
        """解析纯文本文件
        
        Args:
            file_path: 文本文件路径
            
        Returns:
            str: 文本内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except Exception as e:
            raise Exception(f'文本解析失败: {str(e)}')
    
    def _extract_information(self, text):
        """从文本中提取简历信息
        
        Args:
            text: 简历文本
            
        Returns:
            dict: 提取的信息
        """
        info = {
            'name': self._extract_name(text),
            'gender': self._extract_gender(text),
            'age': self._extract_age(text),
            'phone': self._extract_phone(text),
            'email': self._extract_email(text),
            'job_intention': self._extract_job_intention(text),
            'experience': self._extract_experience(text),
            'skills': self._extract_skills(text),
            'work_experience': self._extract_work_experience(text),
            'education': self._extract_education(text),
            'project_experience': self._extract_project_experience(text),
            'certificates': self._extract_certificates(text),
            'salary_expectation': self._extract_salary_expectation(text)
        }
        
        return info
    
    def _extract_name(self, text):
        """提取姓名
        
        Args:
            text: 简历文本
            
        Returns:
            str: 姓名
        """
        # 简单的中文姓名正则，实际情况可能更复杂
        name_pattern = r'([\u4e00-\u9fa5]{2,4})\s*(?:先生|女士|个人简历|简历)'  
        match = re.search(name_pattern, text)
        if match:
            return match.group(1)
        return ''
    
    def _extract_gender(self, text):
        """提取性别
        
        Args:
            text: 简历文本
            
        Returns:
            str: 性别
        """
        if re.search(r'男', text):
            return '男'
        elif re.search(r'女', text):
            return '女'
        return ''
    
    def _extract_age(self, text):
        """提取年龄
        
        Args:
            text: 简历文本
            
        Returns:
            int: 年龄
        """
        age_pattern = r'(\d+)岁'
        match = re.search(age_pattern, text)
        if match:
            return int(match.group(1))
        return 0
    
    def _extract_phone(self, text):
        """提取手机号
        
        Args:
            text: 简历文本
            
        Returns:
            str: 手机号
        """
        phone_pattern = r'1[3-9]\d{9}'
        match = re.search(phone_pattern, text)
        if match:
            return match.group(0)
        return ''
    
    def _extract_email(self, text):
        """提取邮箱
        
        Args:
            text: 简历文本
            
        Returns:
            str: 邮箱
        """
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(email_pattern, text)
        if match:
            return match.group(0)
        return ''
    
    def _extract_job_intention(self, text):
        """提取求职意向
        
        Args:
            text: 简历文本
            
        Returns:
            str: 求职意向
        """
        # 求职意向、应聘职位等
        intention_pattern = r'(?:求职意向|应聘职位|期望职位)[:：]?\s*([^\n]+)'
        match = re.search(intention_pattern, text)
        if match:
            return match.group(1).strip()
        return ''
    
    def _extract_experience(self, text):
        """提取工作年限
        
        Args:
            text: 简历文本
            
        Returns:
            str: 工作年限
        """
        experience_pattern = r'(\d+)年(?:\d+月)?工作经验|工作经验[:：]?\s*(\d+)年'
        match = re.search(experience_pattern, text)
        if match:
            return match.group(1) or match.group(2)
        return ''
    
    def _extract_skills(self, text):
        """提取核心技能
        
        Args:
            text: 简历文本
            
        Returns:
            list: 技能列表
        """
        # 简单提取，实际情况可能更复杂
        skills = []
        
        # 常见技能列表，用于匹配
        common_skills = ['Python', 'Java', 'JavaScript', 'SQL', 'HTML', 'CSS', 
                        'React', 'Vue', 'Flask', 'Django', 'Spring', 'Git', 
                        'Linux', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 
                        'Docker', 'Kubernetes', 'AWS', 'Azure', '机器学习', 
                        '数据分析', '人工智能', '深度学习']
        
        for skill in common_skills:
            if skill in text:
                skills.append(skill)
        
        return skills
    
    def _extract_work_experience(self, text):
        """提取工作经历
        
        Args:
            text: 简历文本
            
        Returns:
            list: 工作经历列表
        """
        # 简化处理，实际情况更复杂
        work_pattern = r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}?\s*[-~至]\s*\d{4}[-/]\d{1,2}[-/]\d{1,2}?|至今).*?([^\n]+公司).*?([^\n]+职位)'
        matches = re.findall(work_pattern, text)
        
        experience_list = []
        for match in matches:
            experience_list.append({
                'period': match[0],
                'company': match[1],
                'position': match[2]
            })
        
        return experience_list
    
    def _extract_education(self, text):
        """提取教育经历
        
        Args:
            text: 简历文本
            
        Returns:
            list: 教育经历列表
        """
        education_pattern = r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}?\s*[-~至]\s*\d{4}[-/]\d{1,2}[-/]\d{1,2}?|至今).*?([^\n]+大学|学院).*?([^\n]+专业)'
        matches = re.findall(education_pattern, text)
        
        education_list = []
        for match in matches:
            education_list.append({
                'period': match[0],
                'school': match[1],
                'major': match[2]
            })
        
        return education_list
    
    def _extract_project_experience(self, text):
        """提取项目经验
        
        Args:
            text: 简历文本
            
        Returns:
            list: 项目经验列表
        """
        # 简化处理
        project_pattern = r'(?:项目名称|项目):\s*([^\n]+)'
        matches = re.findall(project_pattern, text)
        
        project_list = []
        for match in matches:
            project_list.append({
                'name': match.strip()
            })
        
        return project_list
    
    def _extract_certificates(self, text):
        """提取证书荣誉
        
        Args:
            text: 简历文本
            
        Returns:
            list: 证书列表
        """
        certificate_pattern = r'(?:证书|认证|荣誉|奖项):?\s*([^\n]+)'
        matches = re.findall(certificate_pattern, text)
        return [match.strip() for match in matches]
    
    def _extract_salary_expectation(self, text):
        """提取薪资期望
        
        Args:
            text: 简历文本
            
        Returns:
            str: 薪资期望
        """
        salary_pattern = r'(?:薪资期望|期望薪资|薪资要求)[:：]?\s*([^\n]+)'
        match = re.search(salary_pattern, text)
        if match:
            return match.group(1).strip()
        return ''
