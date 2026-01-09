# 智能简历筛选系统 - 启动指南

## 📋 前置要求

### 必需软件
- **Python 3.7+** - [下载地址](https://www.python.org/downloads/)
- **MySQL 5.7+** - [下载地址](https://dev.mysql.com/downloads/mysql/)
- **现代浏览器** - Chrome、Firefox、Edge等

### 可选软件
- **Git** - 用于版本控制
- **Postman** - 用于API测试

---

## 🚀 快速启动（推荐）

### Windows系统

1. **双击运行启动脚本**
   ```
   start.bat
   ```

2. **首次运行会自动**：
   - 创建Python虚拟环境
   - 安装所有依赖包
   - 创建必要的目录
   - 启动Flask后端服务

3. **打开前端页面**
   - 在浏览器中打开 `frontend/index.html`
   - 或使用Live Server等工具启动前端

---

## 📝 手动启动步骤

### 第一步：配置数据库

1. **创建数据库**
   ```sql
   CREATE DATABASE resume_screening CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

2. **创建数据库用户（可选）**
   ```sql
   CREATE USER 'resume_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON resume_screening.* TO 'resume_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

3. **修改配置文件**
   - 编辑 `.env` 文件
   - 修改 `DATABASE_URL` 为你的数据库连接信息
   ```
   DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/resume_screening
   ```

### 第二步：安装Python依赖

1. **创建虚拟环境（推荐）**
   ```bash
   python -m venv venv
   ```

2. **激活虚拟环境**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

3. **安装依赖包**
   ```bash
   pip install -r backend/requirements.txt
   ```

### 第三步：初始化数据库

1. **创建数据表**
   ```bash
   python init_db.py
   ```
   
   如果没有 `init_db.py`，可以在Python交互环境中执行：
   ```python
   from backend.app import app
   from backend.utils.database import db
   
   with app.app_context():
       db.create_all()
       print("数据库表创建成功！")
   ```

### 第四步：启动后端服务

```bash
python backend/app.py
```

服务启动后会显示：
```
* Running on http://0.0.0.0:5000
```

### 第五步：访问前端页面

**方法1：直接打开HTML文件**
- 在浏览器中打开 `frontend/index.html`

**方法2：使用Python HTTP服务器**
```bash
cd frontend
python -m http.server 8080
```
然后访问 `http://localhost:8080`

**方法3：使用VS Code Live Server**
- 安装Live Server插件
- 右键点击 `frontend/index.html`
- 选择 "Open with Live Server"

---

## 🔧 配置说明

### 环境变量配置 (.env)

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接字符串 | mysql+pymysql://root:password@localhost:3306/resume_screening |
| SECRET_KEY | Flask密钥 | dev-secret-key |
| JWT_SECRET_KEY | JWT密钥 | dev-jwt-secret-key |
| DEBUG | 调试模式 | True |
| PORT | 服务端口 | 5000 |
| UPLOAD_FOLDER | 文件上传目录 | ./uploads |

### 匹配算法配置 (backend/config.py)

```python
# 匹配权重配置
MATCHING_WEIGHTS = {
    'job_intention': 0.05,      # 求职意向权重
    'experience': 0.25,          # 工作经验权重
    'hard_skills': 0.40,         # 硬技能权重
    'education': 0.15,           # 教育背景权重
    'project_experience': 0.15   # 项目经验权重
}

# 分级阈值配置
MATCHING_THRESHOLDS = {
    'A': 0.85,  # A级：≥85%
    'B': 0.60,  # B级：60%-84%
    'C': 0.00   # C级：<60%
}
```

---

## 🐛 常见问题

### 1. 数据库连接失败
**错误信息**: `Can't connect to MySQL server`

**解决方法**:
- 确认MySQL服务已启动
- 检查 `.env` 中的数据库配置是否正确
- 确认数据库用户名和密码正确
- 检查数据库是否已创建

### 2. 依赖包安装失败
**错误信息**: `pip install` 报错

**解决方法**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r backend/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 端口被占用
**错误信息**: `Address already in use`

**解决方法**:
- 修改 `.env` 中的 `PORT` 配置
- 或关闭占用5000端口的程序

### 4. 跨域问题
**错误信息**: `CORS policy` 相关错误

**解决方法**:
- 确认后端已安装并启用 `Flask-CORS`
- 检查 `backend/app.py` 中的CORS配置

### 5. 文件上传失败
**解决方法**:
- 确认 `uploads` 目录存在且有写入权限
- 检查文件大小是否超过限制（默认20MB）
- 确认文件格式是否支持（PDF、Word、图片）

---

## 📦 项目结构

```
├── backend/              # 后端代码
│   ├── app.py           # Flask应用入口
│   ├── config.py        # 配置文件
│   ├── models/          # 数据模型
│   ├── routes/          # API路由
│   ├── services/        # 业务逻辑
│   └── utils/           # 工具函数
├── frontend/            # 前端代码
│   ├── index.html       # 登录页
│   ├── dashboard.html   # 仪表盘
│   ├── js/              # JavaScript文件
│   └── css/             # 样式文件
├── uploads/             # 上传文件目录
├── backups/             # 备份目录
├── .env                 # 环境变量配置
├── start.bat            # Windows启动脚本
└── README_启动指南.md   # 本文件
```

---

## 🔐 默认账号

首次启动需要创建管理员账号，可以通过以下方式：

**方法1：使用Python脚本创建**
```python
from backend.app import app
from backend.models.user import User
from backend.utils.database import db

with app.app_context():
    admin = User(
        username='admin',
        email='admin@example.com',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print("管理员账号创建成功！")
```

**方法2：通过API注册**
- 访问注册接口创建账号

---

## 📞 技术支持

如遇到其他问题，请检查：
1. Python版本是否符合要求
2. MySQL服务是否正常运行
3. 所有依赖包是否正确安装
4. 配置文件是否正确设置

---

## 🎯 下一步

启动成功后，你可以：
1. 登录系统（使用创建的管理员账号）
2. 创建JD（职位描述）
3. 上传简历文件
4. 执行智能匹配
5. 查看匹配结果

祝使用愉快！🎉
