#!/usr/bin/env python3
"""
智能简历筛选工具后端应用
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# 创建Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

# 导入配置
from config import Config
app.config.from_object(Config)

# 初始化数据库
from utils.database import db
db.init_app(app)

# 初始化JWT
jwt = JWTManager(app)

# 允许跨域请求
CORS(app)

# 注册路由
from routes.auth import auth_bp
from routes.resume import resume_bp
from routes.jd import jd_bp
from routes.matching import matching_bp
from routes.candidate import candidate_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(resume_bp, url_prefix='/api/resume')
app.register_blueprint(jd_bp, url_prefix='/api/jd')
app.register_blueprint(matching_bp, url_prefix='/api/matching')
app.register_blueprint(candidate_bp, url_prefix='/api/candidate')

# 健康检查路由
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': '简历筛选工具API运行正常'})

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
