#!/usr/bin/env python3
"""
JD相关API路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
import os
from models.jd import JD
from services.jd_analyzer import JDAnalyzer
from services.ocr_service import OCRService
from utils.file_handler import allowed_file, save_file
from utils.database import db
from config import Config

# 创建蓝图
jd_bp = Blueprint('jd', __name__)

@jd_bp.route('/', methods=['GET'])
@jwt_required()
def get_jds():
    """
    获取JD列表
    ---    
    parameters:
        - in: query
          name: page
          schema: {type: integer}
        - in: query
          name: per_page
          schema: {type: integer}
        - in: query
          name: status
          schema: {type: string}
        - in: query
          name: department
          schema: {type: string}
        - in: query
          name: position_name
          schema: {type: string}
    responses:
        200: {description: 获取成功}
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        department = request.args.get('department')
        position_name = request.args.get('position_name')
        
        # 构建查询
        query = JD.query
        
        if status:
            query = query.filter_by(status=status)
        if department:
            query = query.filter(JD.department.like(f'%{department}%'))
        if position_name:
            query = query.filter(JD.position_name.like(f'%{position_name}%'))
        
        # 分页查询
        pagination = query.order_by(JD.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        jds = []
        for jd in pagination.items:
            jds.append({
                'id': jd.id,
                'position_name': jd.position_name,
                'department': jd.department,
                'duties': jd.duties,
                'requirements': jd.requirements,
                'report_to': jd.report_to,
                'salary_range': jd.salary_range,
                'work_location': jd.work_location,
                'recruit_count': jd.recruit_count,
                'status': jd.status,
                'is_default': jd.is_default,
                'created_at': jd.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': jd.updated_at.strftime('%Y-%m-%d %H:%M:%S') if jd.updated_at else None
            })
        
        return jsonify({
            'jds': jds,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/', methods=['POST'])
@jwt_required()
def create_jd():
    """
    创建JD
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        position_name: {type: string}
                        department: {type: string}
                        duties: {type: string}
                        requirements: {type: string}
                        report_to: {type: string}
                        salary_range: {type: string}
                        work_location: {type: string}
                        recruit_count: {type: integer}
                        status: {type: string}
                        is_default: {type: boolean}
                    required: [position_name, requirements]
    responses:
        201: {description: 创建成功}
    """
    try:
        data = request.get_json()
        
        # 校验必填字段
        if not data.get('position_name') or not data.get('requirements'):
            return jsonify({'error': '岗位名称和任职要求不能为空'}), 400
        
        # 如果设置为默认JD，取消其他默认JD
        if data.get('is_default'):
            JD.query.update({JD.is_default: False})
        
        # 创建JD
        jd = JD(
            position_name=data.get('position_name'),
            department=data.get('department'),
            duties=data.get('duties'),
            requirements=data.get('requirements'),
            report_to=data.get('report_to'),
            salary_range=data.get('salary_range'),
            work_location=data.get('work_location'),
            recruit_count=data.get('recruit_count', 1),
            status=data.get('status', 'recruiting'),
            is_default=data.get('is_default', False)
        )
        
        db.session.add(jd)
        db.session.commit()
        
        return jsonify({
            'message': 'JD创建成功',
            'jd': {
                'id': jd.id,
                'position_name': jd.position_name,
                'status': jd.status,
                'is_default': jd.is_default
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/ocr', methods=['POST'])
@jwt_required()
def ocr_jd():
    """
    OCR识别JD截图
    ---    
    consumes: [multipart/form-data]
    parameters:
        - in: formData
          name: image
          type: file
          required: true
    responses:
        200: {description: 识别成功}
        400: {description: 识别失败}
    """
    try:
        if 'image' not in request.files:
            return jsonify({'error': '没有图片上传'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': '没有选择图片'}), 400
        
        if not allowed_file(file.filename, {'jpg', 'jpeg', 'png'}):
            return jsonify({'error': '不支持的图片格式'}), 400
        
        # 保存图片
        filename = secure_filename(file.filename)
        file_path, _ = save_file(file, filename, Config.UPLOAD_FOLDER)
        
        # OCR识别
        ocr_service = OCRService()
        ocr_result = ocr_service.recognize(file_path)
        
        # 分析JD内容
        jd_analyzer = JDAnalyzer()
        jd_info = jd_analyzer.analyze(ocr_result)
        
        # 删除临时图片
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({
            'message': 'OCR识别成功',
            'ocr_result': ocr_result,
            'jd_info': jd_info
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/<int:jd_id>', methods=['GET'])
@jwt_required()
def get_jd(jd_id):
    """
    获取JD详情
    ---    
    parameters:
        - in: path
          name: jd_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 获取成功}
        404: {description: JD不存在}
    """
    try:
        jd = JD.query.get(jd_id)
        
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        
        return jsonify({
            'id': jd.id,
            'position_name': jd.position_name,
            'department': jd.department,
            'duties': jd.duties,
            'requirements': jd.requirements,
            'report_to': jd.report_to,
            'salary_range': jd.salary_range,
            'work_location': jd.work_location,
            'recruit_count': jd.recruit_count,
            'status': jd.status,
            'is_default': jd.is_default,
            'created_at': jd.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': jd.updated_at.strftime('%Y-%m-%d %H:%M:%S') if jd.updated_at else None
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/<int:jd_id>', methods=['PUT'])
@jwt_required()
def update_jd(jd_id):
    """
    更新JD
    ---    
    parameters:
        - in: path
          name: jd_id
          schema: {type: integer}
          required: true
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        position_name: {type: string}
                        department: {type: string}
                        duties: {type: string}
                        requirements: {type: string}
                        report_to: {type: string}
                        salary_range: {type: string}
                        work_location: {type: string}
                        recruit_count: {type: integer}
                        status: {type: string}
                        is_default: {type: boolean}
    responses:
        200: {description: 更新成功}
        404: {description: JD不存在}
    """
    try:
        jd = JD.query.get(jd_id)
        
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        
        data = request.get_json()
        
        # 校验必填字段
        if 'position_name' in data or 'requirements' in data:
            if not data.get('position_name') or not data.get('requirements'):
                return jsonify({'error': '岗位名称和任职要求不能为空'}), 400
        
        # 如果设置为默认JD，取消其他默认JD
        if data.get('is_default'):
            JD.query.update({JD.is_default: False})
            jd.is_default = True
        
        # 更新字段
        if 'position_name' in data:
            jd.position_name = data['position_name']
        if 'department' in data:
            jd.department = data['department']
        if 'duties' in data:
            jd.duties = data['duties']
        if 'requirements' in data:
            jd.requirements = data['requirements']
        if 'report_to' in data:
            jd.report_to = data['report_to']
        if 'salary_range' in data:
            jd.salary_range = data['salary_range']
        if 'work_location' in data:
            jd.work_location = data['work_location']
        if 'recruit_count' in data:
            jd.recruit_count = data['recruit_count']
        if 'status' in data:
            jd.status = data['status']
        
        jd.updated_at = db.func.now()
        db.session.commit()
        
        return jsonify({'message': 'JD更新成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/<int:jd_id>', methods=['DELETE'])
@jwt_required()
def delete_jd(jd_id):
    """
    删除JD
    ---    
    parameters:
        - in: path
          name: jd_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 删除成功}
        404: {description: JD不存在}
    """
    try:
        jd = JD.query.get(jd_id)
        
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        
        db.session.delete(jd)
        db.session.commit()
        
        return jsonify({'message': 'JD删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@jd_bp.route('/<int:jd_id>/copy', methods=['POST'])
@jwt_required()
def copy_jd(jd_id):
    """
    复制JD
    ---    
    parameters:
        - in: path
          name: jd_id
          schema: {type: integer}
          required: true
    responses:
        201: {description: 复制成功}
        404: {description: JD不存在}
    """
    try:
        jd = JD.query.get(jd_id)
        
        if not jd:
            return jsonify({'error': 'JD不存在'}), 404
        
        # 复制JD
        new_jd = JD(
            position_name=f"{jd.position_name} (副本)",
            department=jd.department,
            duties=jd.duties,
            requirements=jd.requirements,
            report_to=jd.report_to,
            salary_range=jd.salary_range,
            work_location=jd.work_location,
            recruit_count=jd.recruit_count,
            status='recruiting',  # 新复制的JD默认状态为招聘中
            is_default=False       # 新复制的JD默认不是默认JD
        )
        
        db.session.add(new_jd)
        db.session.commit()
        
        return jsonify({
            'message': 'JD复制成功',
            'jd': {
                'id': new_jd.id,
                'position_name': new_jd.position_name
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
