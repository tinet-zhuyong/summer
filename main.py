#!/usr/bin/env python3
"""
智能简历筛选系统主程序
"""

import os
import sys
import argparse
from resume_parser import ResumeParser
from job_analyzer import JobAnalyzer
from matcher import Matcher
from report_generator import ReportGenerator
from utils import load_file_content


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='智能简历筛选系统')
    parser.add_argument('--resume-dir', type=str, required=True, 
                        help='简历文件夹路径')
    parser.add_argument('--job-description', type=str, required=True, 
                        help='职位描述文件路径')
    parser.add_argument('--output-dir', type=str, default='output', 
                        help='输出结果文件夹路径')
    parser.add_argument('--threshold', type=float, default=0.7, 
                        help='匹配度阈值，高于此值的简历将被选中')
    
    args = parser.parse_args()
    
    # 创建输出目录
    os.makedirs(args.output_dir, exist_ok=True)
    
    print("=" * 60)
    print("智能简历筛选系统启动")
    print("=" * 60)
    
    # 1. 解析职位描述
    print("\n1. 正在分析职位描述...")
    job_analyzer = JobAnalyzer()
    job_description = load_file_content(args.job_description)
    job_requirements = job_analyzer.analyze(job_description)
    
    print(f"   职位要求关键词: {', '.join(job_requirements['keywords'])}")
    print(f"   学历要求: {job_requirements['education']}")
    print(f"   工作经验要求: {job_requirements['experience']} 年")
    
    # 2. 解析所有简历
    print("\n2. 正在解析简历...")
    resume_parser = ResumeParser()
    resumes = []
    
    # 获取简历文件夹中的所有文件
    resume_files = [f for f in os.listdir(args.resume_dir) 
                   if os.path.isfile(os.path.join(args.resume_dir, f))]
    
    if not resume_files:
        print("   错误: 简历文件夹中没有文件")
        sys.exit(1)
    
    for resume_file in resume_files:
        resume_path = os.path.join(args.resume_dir, resume_file)
        print(f"   解析: {resume_file}")
        
        try:
            resume_content = load_file_content(resume_path)
            resume_data = resume_parser.parse(resume_content)
            resume_data['filename'] = resume_file
            resumes.append(resume_data)
        except Exception as e:
            print(f"   解析失败: {resume_file} - {str(e)}")
    
    print(f"   成功解析 {len(resumes)} 份简历")
    
    # 3. 匹配简历与职位要求
    print("\n3. 正在匹配简历与职位要求...")
    matcher = Matcher()
    matched_resumes = []
    
    for resume in resumes:
        match_score = matcher.match(resume, job_requirements)
        resume['match_score'] = match_score
        matched_resumes.append(resume)
    
    # 按匹配度排序
    matched_resumes.sort(key=lambda x: x['match_score'], reverse=True)
    
    # 4. 生成筛选报告
    print("\n4. 正在生成筛选报告...")
    report_generator = ReportGenerator()
    report_path = os.path.join(args.output_dir, '筛选报告.html')
    
    report_generator.generate(
        matched_resumes=matched_resumes,
        job_requirements=job_requirements,
        output_path=report_path,
        threshold=args.threshold
    )
    
    # 5. 统计结果
    selected_resumes = [r for r in matched_resumes if r['match_score'] >= args.threshold]
    
    print("\n" + "=" * 60)
    print("筛选完成！")
    print("=" * 60)
    print(f"总简历数: {len(matched_resumes)}")
    print(f"选中简历数: {len(selected_resumes)}")
    print(f"筛选通过率: {len(selected_resumes)/len(matched_resumes):.2%}")
    print(f"报告路径: {report_path}")
    print(f"匹配度最高的简历: {matched_resumes[0]['filename']} ({matched_resumes[0]['match_score']:.2%})")
    

if __name__ == "__main__":
    main()