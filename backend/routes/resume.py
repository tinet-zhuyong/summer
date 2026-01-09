#!/usr/bin/env python3
"""
简历相关API路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
import os
import time
from models.resume import Resume
from services.resume_parser import ResumeParser
from utils.file_handler import allowed_file, save_file
from utils.database import db
from config import Config
import pandas as pd
from io import BytesIO

# 创建蓝图
resume_bp = Blueprint('resume', __name__)

@resume_bp.route('/', methods=['GET'])
@jwt_required()
def get_resumes():
    """
    获取简历列表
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
          name: format
          schema: {type: string}
        - in: query
          name: upload_time_start
          schema: {type: string}
        - in: query
          name: upload_time_end
          schema: {type: string}
    responses:
        200: {description: 获取成功}
    """
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        file_format = request.args.get('format')
        upload_time_start = request.args.get('upload_time_start')
        upload_time_end = request.args.get('upload_time_end')
        
        # 构建查询
        query = Resume.query
        
        if status:
            query = query.filter_by(status=status)
        if file_format:
            query = query.filter_by(file_format=file_format)
        if upload_time_start:
            query = query.filter(Resume.upload_time >= upload_time_start)
        if upload_time_end:
            query = query.filter(Resume.upload_time <= upload_time_end)
        
        # 分页查询
        pagination = query.order_by(Resume.upload_time.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        resumes = []
        for resume in pagination.items:
            resumes.append({
                'id': resume.id,
                'filename': resume.filename,
                'file_path': resume.file_path,
                'file_format': resume.file_format,
                'file_size': resume.file_size,
                'status': resume.status,
                'parse_result': resume.parse_result,
                'upload_time': resume.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
                'parse_time': resume.parse_time.strftime('%Y-%m-%d %H:%M:%S') if resume.parse_time else None,
                'is_duplicate': resume.is_duplicate
            })
        
        return jsonify({
            'resumes': resumes,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_resume():
    """
    上传简历
    ---    
    consumes: [multipart/form-data]
    parameters:
        - in: formData
          name: files
          type: array
          items: {type: file}
          required: true
    responses:
        200: {description: 上传成功}
        400: {description: 上传失败}
    """
    try:
        # 检查是否有文件上传
        if 'files' not in request.files:
            return jsonify({'error': '没有文件上传'}), 400
        
        files = request.files.getlist('files')
        
        # 检查文件数量
        if len(files) > Config.BATCH_UPLOAD_LIMIT:
            return jsonify({'error': f'单次上传文件数量不能超过{Config.BATCH_UPLOAD_LIMIT}个'}), 400
        
        uploaded_files = []
        
        for file in files:
            if file.filename == '':
                continue
            
            if file and allowed_file(file.filename):
                # 保存文件
                filename = secure_filename(file.filename)
                file_path, file_size = save_file(file, filename, Config.UPLOAD_FOLDER)
                
                # 获取文件格式
                file_format = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
                
                # 创建简历记录
                resume = Resume(
                    filename=filename,
                    file_path=file_path,
                    file_format=file_format,
                    file_size=file_size,
                    status='pending',  # 待解析
                    parse_result={},
                    is_duplicate=False
                )
                
                db.session.add(resume)
                uploaded_files.append(resume)
            else:
                return jsonify({'error': f'不支持的文件格式: {file.filename}'}), 400
        
        db.session.commit()
        
        # 异步解析简历（实际项目中应使用Celery等任务队列）
        # 这里简化处理，同步解析
        parser = ResumeParser()
        for resume in uploaded_files:
            try:
                parse_result = parser.parse(resume.file_path)
                resume.parse_result = parse_result
                resume.status = 'success'
                resume.parse_time = db.func.now()
            except Exception as e:
                resume.status = 'failed'
                resume.parse_error = str(e)
        
        db.session.commit()
        
        return jsonify({
            'message': '简历上传成功',
            'uploaded_count': len(uploaded_files),
            'resumes': [{
                'id': r.id,
                'filename': r.filename,
                'status': r.status
            } for r in uploaded_files]
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/export', methods=['GET'])
@jwt_required()
def export_resumes():
    """
    导出简历记录
    ---    
    parameters:
        - in: query
          name: status
          schema: {type: string}
        - in: query
          name: format
          schema: {type: string}
        - in: query
          name: upload_time_start
          schema: {type: string}
        - in: query
          name: upload_time_end
          schema: {type: string}
    responses:
        200: {description: 导出成功}
    """
    try:
        # 获取查询参数
        status = request.args.get('status')
        file_format = request.args.get('format')
        upload_time_start = request.args.get('upload_time_start')
        upload_time_end = request.args.get('upload_time_end')
        
        # 构建查询
        query = Resume.query
        
        if status:
            query = query.filter_by(status=status)
        if file_format:
            query = query.filter_by(file_format=file_format)
        if upload_time_start:
            query = query.filter(Resume.upload_time >= upload_time_start)
        if upload_time_end:
            query = query.filter(Resume.upload_time <= upload_time_end)
        
        # 获取所有符合条件的记录
        resumes = query.order_by(Resume.upload_time.desc()).all()
        
        # 转换为DataFrame
        data = []
        for resume in resumes:
            data.append({
                'ID': resume.id,
                '文件名': resume.filename,
                '格式': resume.file_format,
                '大小': resume.file_size,
                '状态': resume.status,
                '上传时间': resume.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
                '解析时间': resume.parse_time.strftime('%Y-%m-%d %H:%M:%S') if resume.parse_time else None,
                '是否重复': '是' if resume.is_duplicate else '否'
            })
        
        df = pd.DataFrame(data)
        
        # 生成Excel文件
        output = BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False, sheet_name='简历记录')
        output.seek(0)
        
        # 构建响应
        from flask import send_file
        return send_file(
            output,
            download_name=f'简历记录_{time.strftime("%Y%m%d_%H%M%S")}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/<int:resume_id>', methods=['GET'])
@jwt_required()
def get_resume(resume_id):
    """
    获取简历详情
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 获取成功}
        404: {description: 简历不存在}
    """
    try:
        resume = Resume.query.get(resume_id)
        
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        
        return jsonify({
            'id': resume.id,
            'filename': resume.filename,
            'file_path': resume.file_path,
            'file_format': resume.file_format,
            'file_size': resume.file_size,
            'status': resume.status,
            'parse_result': resume.parse_result,
            'parse_error': resume.parse_error,
            'upload_time': resume.upload_time.strftime('%Y-%m-%d %H:%M:%S'),
            'parse_time': resume.parse_time.strftime('%Y-%m-%d %H:%M:%S') if resume.parse_time else None,
            'is_duplicate': resume.is_duplicate
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/<int:resume_id>', methods=['DELETE'])
@jwt_required()
def delete_resume(resume_id):
    """
    删除简历
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 删除成功}
        404: {description: 简历不存在}
    """
    try:
        resume = Resume.query.get(resume_id)
        
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        
        # 删除文件
        if os.path.exists(resume.file_path):
            os.remove(resume.file_path)
        
        # 删除数据库记录
        db.session.delete(resume)
        db.session.commit()
        
        return jsonify({'message': '简历删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/<int:resume_id>/parse', methods=['POST'])
@jwt_required()
def parse_resume(resume_id):
    """
    重新解析简历
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
    responses:
        200: {description: 解析成功}
        404: {description: 简历不存在}
    """
    try:
        resume = Resume.query.get(resume_id)
        
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        
        # 解析简历
        parser = ResumeParser()
        parse_result = parser.parse(resume.file_path)
        
        # 更新简历记录
        resume.parse_result = parse_result
        resume.status = 'success'
        resume.parse_time = db.func.now()
        resume.parse_error = None
        
        db.session.commit()
        
        return jsonify({
            'message': '简历解析成功',
            'parse_result': parse_result
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@resume_bp.route('/<int:resume_id>/update', methods=['PUT'])
@jwt_required()
def update_resume(resume_id):
    """
    更新简历解析结果
    ---    
    parameters:
        - in: path
          name: resume_id
          schema: {type: integer}
          required: true
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        parse_result: {type: object}
    responses:
        200: {description: 更新成功}
        404: {description: 简历不存在}
    """
    try:
        resume = Resume.query.get(resume_id)
        
        if not resume:
            return jsonify({'error': '简历不存在'}), 404
        
        data = request.get_json()
        parse_result = data.get('parse_result')
        
        if parse_result:
            resume.parse_result = parse_result
            db.session.commit()
        
        return jsonify({'message': '简历更新成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
