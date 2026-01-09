#!/usr/bin/env python3
"""
候选人相关API路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.matching import MatchingResult, MatchGrade
from models.resume import Resume
from models.jd import JD
from utils.database import db
from config import Config

# 创建蓝图
candidate_bp = Blueprint('candidate', __name__)

@candidate_bp.route('/', methods=['GET'])
@jwt_required()
def get_candidates():
    """
    获取候选人列表
    ---    
    parameters:
        - in: query
          name: page
          schema: {type: integer}
        - in: query
          name: per_page
          schema: {type: integer}
        - in: query
          name: grade
          schema: {type: string}
        - in: query
          name: jd_id
          schema: {type: integer}
        - in: query
          name: match_score_min
          schema: {type: number}
        - in: query
          name: match_score_max
          schema: {type: number}
        - in: query
          name: job_intention
          schema: {type: string}
        - in: query
          name: experience_min
          schema: {type: integer}
    responses:
        200: {description: 获取成功}
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        grade = request.args.get('grade')
        jd_id = request.args.get('jd_id', type=int)
        match_score_min = request.args.get('match_score_min', type=float)
        match_score_max = request.args.get('match_score_max', type=float)
        job_intention = request.args.get('job_intention')
        experience_min = request.args.get('experience_min', type=int)
        
        # 构建查询
        query = MatchingResult.query.join(Resume).join(JD)
        
        if grade:
            query = query.filter_by(grade=MatchGrade(grade))
        if jd_id:
            query = query.filter_by(jd_id=jd_id)
        if match_score_min is not None:
            query = query.filter(MatchingResult.match_score >= match_score_min)
        if match_score_max is not None:
            query = query.filter(MatchingResult.match_score <= match_score_max)
        
        # 分页查询
        pagination = query.order_by(MatchingResult.match_time.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        candidates = []
        for match in pagination.items:
            candidates.append({
                'id': match.id,
                'match_score': match.match_score,
                'grade': match.grade.value,
                'match_time': match.match_time.strftime('%Y-%m-%d %H:%M:%S'),
                'resume': {
                    'id': match.resume.id,
                    'filename': match.resume.filename,
                    'file_path': match.resume.file_path,
                    'file_format': match.resume.file_format,
                    'parse_result': match.resume.get_parse_result(),
                    'upload_time': match.resume.upload_time.strftime('%Y-%m-%d %H:%M:%S')
                },
                'jd': {
                    'id': match.jd.id,
                    'title': match.jd.title,
                    'department': match.jd.department,
                    'location': match.jd.location
                }
            })
        
        return jsonify({
            'candidates': candidates,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@candidate_bp.route('/<int:match_id>', methods=['GET'])
@jwt_required()
def get_candidate_detail(match_id):
    """
    获取候选人详情
    ---    
    parameters:
        - in: path
          name: match_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 获取成功}
        404: {description: 候选人不存在}
    """
    try:
        match = MatchingResult.query.get(match_id)
        
        if not match:
            return jsonify({'error': '候选人不存在'}), 404
        
        return jsonify({
            'id': match.id,
            'match_score': match.match_score,
            'grade': match.grade.value,
            'match_details': match.get_match_details(),
            'match_reason': match.match_reason,
            'match_time': match.match_time.strftime('%Y-%m-%d %H:%M:%S'),
            'is_manual_grade': match.is_manual_grade,
            'manual_grade_reason': match.manual_grade_reason,
            'manual_grade_time': match.manual_grade_time.strftime('%Y-%m-%d %H:%M:%S') if match.manual_grade_time else None,
            'resume': {
                'id': match.resume.id,
                'filename': match.resume.filename,
                'file_path': match.resume.file_path,
                'file_format': match.resume.file_format,
                'file_size': match.resume.file_size,
                'parse_result': match.resume.get_parse_result(),
                'upload_time': match.resume.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
                'parse_time': match.resume.parse_time.strftime('%Y-%m-%d %H:%M:%S') if match.resume.parse_time else None
            },
            'jd': {
                'id': match.jd.id,
                'title': match.jd.title,
                'department': match.jd.department,
                'responsibilities': match.jd.responsibilities,
                'requirements': match.jd.get_requirements(),
                'location': match.jd.location
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@candidate_bp.route('/<int:match_id>/grade', methods=['PUT'])
@jwt_required()
def update_candidate_grade(match_id):
    """
    更新候选人匹配等级
    ---    
    parameters:
        - in: path
          name: match_id
          schema: {type: integer}
          required: true
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        grade: {type: string, enum: ['A', 'B', 'C']}
                        reason: {type: string}
    responses:
        200: {description: 更新成功}
        404: {description: 候选人不存在}
    """
    try:
        match = MatchingResult.query.get(match_id)
        
        if not match:
            return jsonify({'error': '候选人不存在'}), 404
        
        data = request.get_json()
        grade = data.get('grade')
        reason = data.get('reason')
        
        if not grade:
            return jsonify({'error': '等级不能为空'}), 400
        
        # 更新等级
        match.grade = MatchGrade(grade)
        match.is_manual_grade = True
        match.manual_grade_reason = reason
        match.manual_grade_time = db.func.now()
        match.manual_grade_user_id = get_jwt_identity()
        
        db.session.commit()
        
        return jsonify({
            'message': '等级更新成功',
            'match': match.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@candidate_bp.route('/batch/grade', methods=['PUT'])
@jwt_required()
def batch_update_candidate_grade():
    """
    批量更新候选人匹配等级
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        match_ids: {type: array, items: {type: integer}}
                        grade: {type: string, enum: ['A', 'B', 'C']}
                        reason: {type: string}
    responses:
        200: {description: 更新成功}
    """
    try:
        data = request.get_json()
        match_ids = data.get('match_ids', [])
        grade = data.get('grade')
        reason = data.get('reason')
        
        if not match_ids or not grade:
            return jsonify({'error': '匹配ID列表和等级不能为空'}), 400
        
        # 更新多个匹配结果
        updated_count = MatchingResult.query.filter(
            MatchingResult.id.in_(match_ids)
        ).update({
            'grade': MatchGrade(grade),
            'is_manual_grade': True,
            'manual_grade_reason': reason,
            'manual_grade_time': db.func.now(),
            'manual_grade_user_id': get_jwt_identity()
        }, synchronize_session=False)
        
        db.session.commit()
        
        return jsonify({
            'message': f'成功更新{updated_count}个候选人等级',
            'updated_count': updated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@candidate_bp.route('/export', methods=['POST'])
@jwt_required()
def export_candidates():
    """
    导出候选人列表
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        match_ids: {type: array, items: {type: integer}}
                        fields: {type: array, items: {type: string}}
    responses:
        200: {description: 导出成功}
    """
    try:
        data = request.get_json()
        match_ids = data.get('match_ids', [])
        fields = data.get('fields', [])
        
        if not match_ids:
            return jsonify({'error': '匹配ID列表不能为空'}), 400
        
        # 查询需要导出的数据
        matches = MatchingResult.query.filter(MatchingResult.id.in_(match_ids)).all()
        
        # 这里简化处理，实际项目中应使用pandas等库生成Excel
        export_data = []
        for match in matches:
            resume_data = match.resume.get_parse_result()
            row = {
                '姓名': resume_data.get('name', ''),
                '性别': resume_data.get('gender', ''),
                '年龄': resume_data.get('age', ''),
                '联系方式': resume_data.get('phone', '') + ' / ' + resume_data.get('email', ''),
                '求职意向': resume_data.get('job_intention', ''),
                '工作年限': resume_data.get('experience', ''),
                '核心技能': ', '.join(resume_data.get('skills', [])),
                '匹配度': f'{match.match_score * 100:.1f}%',
                '匹配等级': match.grade.value,
                '匹配时间': match.match_time.strftime('%Y-%m-%d %H:%M:%S')
            }
            export_data.append(row)
        
        # 这里应该返回Excel文件的下载链接
        # 简化处理，返回JSON数据
        return jsonify({
            'message': '导出成功',
            'export_data': export_data,
            'export_count': len(export_data)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
