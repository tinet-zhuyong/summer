# 智能简历筛选工具项目结构

## 项目概述
基于用户需求，开发一个可实际部署、功能闭环、适配企业HR日常工作流程的智能简历筛选工具网站。

## 目录结构
```
├── frontend/                  # 前端代码
│   ├── index.html            # 登录页面
│   ├── dashboard.html        # 仪表盘
│   ├── resume-upload.html    # 简历导入页面
│   ├── jd-management.html    # JD管理页面
│   ├── matching.html         # 匹配结果页面
│   ├── candidate-detail.html # 候选人详情页面
│   ├── css/
│   │   ├── tailwind.min.css  # Tailwind CSS
│   │   └── custom.css        # 自定义样式
│   ├── js/
│   │   ├── app.js            # 主应用脚本
│   │   ├── resume-upload.js  # 简历上传功能
│   │   ├── jd-management.js  # JD管理功能
│   │   ├── matching.js       # 匹配功能
│   │   └── candidate-detail.js # 候选人详情功能
│   └── assets/               # 静态资源
│       └── images/           # 图片资源
├── backend/                  # 后端代码
│   ├── app.py                # Flask应用入口
│   ├── models/               # 数据库模型
│   │   ├── user.py           # 用户模型
│   │   ├── resume.py         # 简历模型
│   │   ├── jd.py             # JD模型
│   │   └── matching.py       # 匹配结果模型
│   ├── routes/               # API路由
│   │   ├── auth.py           # 认证路由
│   │   ├── resume.py         # 简历路由
│   │   ├── jd.py             # JD路由
│   │   ├── matching.py       # 匹配路由
│   │   └── candidate.py      # 候选人路由
│   ├── services/             # 业务逻辑
│   │   ├── resume_parser.py  # 简历解析服务
│   │   ├── jd_analyzer.py    # JD分析服务
│   │   ├── matcher.py        # 匹配服务
│   │   └── ocr_service.py    # OCR服务
│   ├── utils/                # 工具函数
│   │   ├── file_handler.py   # 文件处理
│   │   ├── security.py       # 安全工具
│   │   └── database.py       # 数据库连接
│   ├── config.py             # 配置文件
│   └── requirements.txt      # 依赖包
├── docs/                     # 文档
│   ├── deployment.md         # 部署文档
│   ├── user_manual.md        # 用户操作手册
│   └── api_doc.md            # API文档
├── config/                   # 配置文件
│   ├── database.ini          # 数据库配置
│   └── ocr.ini               # OCR服务配置
└── README.md                 # 项目说明
```

## 核心功能模块

1. **简历导入与解析模块**
   - 支持PDF、Word、图片格式
   - 批量上传与解析
   - 自动去重功能
   - 解析记录管理

2. **JD管理与截图识别模块**
   - 截图识别JD信息
   - 手动录入与模板导入
   - JD状态管理

3. **简历与JD智能匹配分级模块**
   - 自定义分级规则
   - 多维度匹配算法
   - 批量匹配与手动调整

4. **候选人列表与详情模块**
   - 分级展示与筛选
   - 详细信息查看
   - 批量操作与导出

5. **基础功能模块**
   - 消息提醒
   - 权限管理
   - 数据统计与仪表盘
