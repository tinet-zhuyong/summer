#!/usr/bin/env python3
"""
匹配结果相关API路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models.matching import MatchingResult
from models.resume import Resume
from models.jd import JD
from services.matcher import Matcher
from utils.database import db
from config import Config

# 创建蓝图
matching_bp = Blueprint('matching', __name__)

@matching_bp.route('/', methods=['GET'])
@jwt_required()
def get_matching_results():
    """
    获取匹配结果列表
    ---    
    parameters:
        - in: query
          name: page
          schema: {type: integer}
        - in: query
          name: per_page
          schema: {type: integer}
        - in: query
          name: jd_id
          schema: {type: integer}
        - in: query
          name: grade
          schema: {type: string}
        - in: query
          name: min_score
          schema: {type: number}
        - in: query
          name: max_score
          schema: {type: number}
    responses:
        200: {description: 获取成功}
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        jd_id = request.args.get('jd_id', type=int)
        grade = request.args.get('grade')
        min_score = request.args.get('min_score', type=float)
        max_score = request.args.get('max_score', type=float)
        
        # 构建查询
        query = MatchingResult.query
        
        if jd_id:
            query = query.filter_by(jd_id=jd_id)
        if grade:
            query = query.filter_by(grade=grade)
        if min_score is not None:
            query = query.filter(MatchingResult.match_score >= min_score)
        if max_score is not None:
            query = query.filter(MatchingResult.match_score <= max_score)
        
        # 分页查询
        pagination = query.order_by(MatchingResult.match_score.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        results = []
        for result in pagination.items:
            results.append({
                'id': result.id,
                'resume_id': result.resume_id,
                'jd_id': result.jd_id,
                'match_score': result.match_score,
                'grade': result.grade,
                'match_details': result.match_details,
                'created_at': result.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': result.updated_at.strftime('%Y-%m-%d %H:%M:%S') if result.updated_at else None,
                'adjusted_by': result.adjusted_by,
                'adjust_reason': result.adjust_reason
            })
        
        return jsonify({
            'results': results,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@matching_bp.route('/<int:resume_id>/<int:jd_id>', methods=['POST'])
@jwt_required()
def match_resume_jd(resume_id, jd_id):
    """
    单个简历与JD匹配
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
        - in: path
          name: jd_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 匹配成功}
        404: {description: 简历或JD不存在}
    """
    try:
        # 查询简历和JD
        resume = Resume.query.get(resume_id)
        jd = JD.query.get(jd_id)
        
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        if jd.status != 'recruiting':
            return jsonify({'error': '该JD已关闭，无法进行匹配'}), 400
        if resume.status != 'success':
            return jsonify({'error': '简历解析失败，无法进行匹配'}), 400
        
        # 执行匹配
        matcher = Matcher()
        match_result = matcher.match(resume.parse_result, {
            'position_name': jd.position_name,
            'requirements': jd.requirements
        })
        
        # 确定匹配等级
        if match_result['match_score'] >= Config.MATCHING_THRESHOLDS['A']:
            grade = 'A'
        elif match_result['match_score'] >= Config.MATCHING_THRESHOLDS['B']:
            grade = 'B'
        else:
            grade = 'C'
        
        # 保存匹配结果
        matching_result = MatchingResult(
            resume_id=resume_id,
            jd_id=jd_id,
            match_score=match_result['match_score'],
            grade=grade,
            match_details=match_result['match_details']
        )
        
        db.session.add(matching_result)
        db.session.commit()
        
        return jsonify({
            'message': '匹配成功',
            'matching_result': {
                'id': matching_result.id,
                'resume_id': resume_id,
                'jd_id': jd_id,
                'match_score': match_result['match_score'],
                'grade': grade,
                'match_details': match_result['match_details']
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@matching_bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_match():
    """
    批量匹配简历与JD
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        resume_ids: {type: array, items: {type: integer}}
                        jd_id: {type: integer}
                    required: [resume_ids, jd_id]
    responses:
        200: {description: 批量匹配成功}
    """
    try:
        data = request.get_json()
        resume_ids = data.get('resume_ids', [])
        jd_id = data.get('jd_id')
        
        if not resume_ids or not jd_id:
            return jsonify({'error': '简历ID列表和JD ID不能为空'}), 400
        
        # 查询JD
        jd = JD.query.get(jd_id)
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        if jd.status != 'recruiting':
            return jsonify({'error': '该JD已关闭，无法进行匹配'}), 400
        
        # 查询简历
        resumes = Resume.query.filter(Resume.id.in_(resume_ids)).all()
        valid_resumes = [r for r in resumes if r.status == 'success']
        
        # 执行批量匹配
        matcher = Matcher()
        results = []
        
        for resume in valid_resumes:
            try:
                match_result = matcher.match(resume.parse_result, {
                    'position_name': jd.position_name,
                    'requirements': jd.requirements
                })
                
                # 确定匹配等级
                if match_result['match_score'] >= Config.MATCHING_THRESHOLDS['A']:
                    grade = 'A'
                elif match_result['match_score'] >= Config.MATCHING_THRESHOLDS['B']:
                    grade = 'B'
                else:
                    grade = 'C'
                
                # 保存匹配结果
                matching_result = MatchingResult(
                    resume_id=resume.id,
                    jd_id=jd_id,
                    match_score=match_result['match_score'],
                    grade=grade,
                    match_details=match_result['match_details']
                )
                
                db.session.add(matching_result)
                results.append({
                    'resume_id': resume.id,
                    'match_score': match_result['match_score'],
                    'grade': grade,
                    'status': 'success'
                })
                
            except Exception as e:
                results.append({
                    'resume_id': resume.id,
                    'status': 'failed',
                    'error': str(e)
                })
        
        db.session.commit()
        
        return jsonify({
            'message': f'批量匹配完成，成功匹配 {len([r for r in results if r["status"] == "success"])} 份简历',
            'results': results
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@matching_bp.route('/<int:matching_id>', methods=['GET'])
@jwt_required()
def get_matching_result(matching_id):
    """
    获取匹配结果详情
    ---    
    parameters:
        - in: path
          name: matching_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 获取成功}
        404: {description: 匹配结果不存在}
    """
    try:
        result = MatchingResult.query.get(matching_id)
        
        if not result:
            return jsonify({'error': '匹配结果不存在'}), 404
        
        return jsonify({
            'id': result.id,
            'resume_id': result.resume_id,
            'jd_id': result.jd_id,
            'match_score': result.match_score,
            'grade': result.grade,
            'match_details': result.match_details,
            'created_at': result.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': result.updated_at.strftime('%Y-%m-%d %H:%M:%S') if result.updated_at else None,
            'adjusted_by': result.adjusted_by,
            'adjust_reason': result.adjust_reason
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@matching_bp.route('/<int:matching_id>/grade', methods=['PUT'])
@jwt_required()
def adjust_grade(matching_id):
    """
    调整匹配等级
    ---    
    parameters:
        - in: path
          name: matching_id
          schema: {type: integer}
          required: true
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        grade: {type: string, enum: [A, B, C]}
                        reason: {type: string}
                        adjusted_by: {type: string}
                    required: [grade, reason]
    responses:
        200: {description: 调整成功}
        404: {description: 匹配结果不存在}
    """
    try:
        result = MatchingResult.query.get(matching_id)
        
        if not result:
            return jsonify({'error': '匹配结果不存在'}), 404
        
        data = request.get_json()
        grade = data.get('grade')
        reason = data.get('reason')
        adjusted_by = data.get('adjusted_by', 'system')
        
        if not grade or grade not in ['A', 'B', 'C']:
            return jsonify({'error': '请输入有效的等级（A/B/C）'}), 400
        
        if not reason:
            return jsonify({'error': '请输入调整原因'}), 400
        
        # 更新等级
        result.grade = grade
        result.adjust_reason = reason
        result.adjusted_by = adjusted_by
        result.updated_at = db.func.now()
        
        db.session.commit()
        
        return jsonify({
            'message': '等级调整成功',
            'matching_result': {
                'id': result.id,
                'grade': result.grade,
                'adjust_reason': result.adjust_reason,
                'adjusted_by': result.adjusted_by
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@matching_bp.route('/default-jd/<int:resume_id>', methods=['POST'])
@jwt_required()
def match_with_default_jd(resume_id):
    """
    简历与默认JD匹配
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 匹配成功}
        404: {description: 简历不存在或默认JD不存在}
    """
    try:
        # 查询简历
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        if resume.status != 'success':
            return jsonify({'error': '简历解析失败，无法进行匹配'}), 400
        
        # 查询默认JD
        default_jd = JD.query.filter_by(is_default=True).first()
        if not default_jd:
            return jsonify({'error': '未设置默认JD'}), 404
        if default_jd.status != 'recruiting':
            return jsonify({'error': '默认JD已关闭，无法进行匹配'}), 400
        
        # 执行匹配
        matcher = Matcher()
        match_result = matcher.match(resume.parse_result, {
            'position_name': default_jd.position_name,
            'requirements': default_jd.requirements
        })
        
        # 确定匹配等级
        if match_result['match_score'] >= Config.MATCHING_THRESHOLDS['A']:
            grade = 'A'
        elif match_result['match_score'] >= Config.MATCHING_THRESHOLDS['B']:
            grade = 'B'
        else:
            grade = 'C'
        
        # 保存匹配结果
        matching_result = MatchingResult(
            resume_id=resume_id,
            jd_id=default_jd.id,
            match_score=match_result['match_score'],
            grade=grade,
            match_details=match_result['match_details']
        )
        
        db.session.add(matching_result)
        db.session.commit()
        
        return jsonify({
            'message': '与默认JD匹配成功',
            'matching_result': {
                'id': matching_result.id,
                'resume_id': resume_id,
                'jd_id': default_jd.id,
                'match_score': match_result['match_score'],
                'grade': grade,
                'match_details': match_result['match_details']
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
