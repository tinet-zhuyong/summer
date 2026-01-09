#!/usr/bin/env python3
"""
数据库初始化脚本
"""

import sys
import os

# 添加项目路径到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import app
from backend.utils.database import db
from backend.models.user import User
from backend.models.resume import Resume
from backend.models.jd import JD
from backend.models.matching import MatchingResult

def init_database():
    """初始化数据库"""
    print("=" * 60)
    print("智能简历筛选系统 - 数据库初始化")
    print("=" * 60)
    
    with app.app_context():
        try:
            # 创建所有表
            print("\n[1/3] 正在创建数据库表...")
            db.create_all()
            print("✓ 数据库表创建成功")
            
            # 检查是否已有管理员账号
            print("\n[2/3] 检查管理员账号...")
            admin = User.query.filter_by(username='admin').first()
            
            if not admin:
                print("未找到管理员账号，正在创建...")
                admin = User(
                    username='admin',
                    email='admin@example.com',
                    role='admin'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                print("✓ 管理员账号创建成功")
                print("  用户名: admin")
                print("  密码: admin123")
                print("  ⚠️  请在生产环境中修改默认密码！")
            else:
                print("✓ 管理员账号已存在")
            
            # 创建必要的目录
            print("\n[3/3] 创建必要的目录...")
            directories = ['uploads', 'backups', 'logs']
            for directory in directories:
                if not os.path.exists(directory):
                    os.makedirs(directory)
                    print(f"✓ 创建目录: {directory}")
                else:
                    print(f"✓ 目录已存在: {directory}")
            
            print("\n" + "=" * 60)
            print("数据库初始化完成！")
            print("=" * 60)
            print("\n可以使用以下命令启动应用:")
            print("  python backend/app.py")
            print("\n或使用启动脚本:")
            print("  start.bat (Windows)")
            print("\n")
            
        except Exception as e:
            print(f"\n❌ 初始化失败: {str(e)}")
            print("\n请检查:")
            print("  1. MySQL服务是否已启动")
            print("  2. .env文件中的数据库配置是否正确")
            print("  3. 数据库是否已创建")
            sys.exit(1)

if __name__ == '__main__':
    init_database()
