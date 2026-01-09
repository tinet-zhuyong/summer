#!/usr/bin/env python3
"""
认证相关API路由
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from models.user import User
from utils.database import db

# 创建蓝图
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        username: {type: string}
                        password: {type: string}
                    required: [username, password]
    responses:
        200: {description: 登录成功}
        401: {description: 用户名或密码错误}
    """
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': '用户名和密码不能为空'}), 400
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        if not user or not check_password_hash(user.password_hash, password):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        # 创建访问令牌
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role,
                'name': user.name
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    用户登出
    ---    
    responses:
        200: {description: 登出成功}
    """
    # JWT是无状态的，前端删除token即可
    return jsonify({'message': '登出成功'}), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """
    获取当前用户信息
    ---    
    responses:
        200: {description: 获取成功}
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({
        'id': user.id,
        'username': user.username,
        'role': user.role,
        'name': user.name,
        'email': user.email,
        'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S')
    }), 200

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """
    修改密码
    ---    
    requestBody:
        required: true
        content:
            application/json:
                schema:
                    type: object
                    properties:
                        old_password: {type: string}
                        new_password: {type: string}
                    required: [old_password, new_password]
    responses:
        200: {description: 修改成功}
        400: {description: 参数错误}
        401: {description: 旧密码错误}
    """
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': '用户不存在'}), 404
        
        data = request.get_json()
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            return jsonify({'error': '旧密码和新密码不能为空'}), 400
        
        # 验证旧密码
        if not check_password_hash(user.password_hash, old_password):
            return jsonify({'error': '旧密码错误'}), 401
        
        # 更新密码
        user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        
        return jsonify({'message': '密码修改成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
