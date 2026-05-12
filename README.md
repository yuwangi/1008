# 极简博客系统 (Minimalist Flask Blog)

这是一个基于 Flask 框架开发的现代化响应式博客系统，专为作业目标量身打造，涵盖了完整的 Web 开发链路。

## 🛠 技术栈
- **Backend**: Python 3.11 + Flask 2.3
- **ORM**: SQLAlchemy + SQLite
- **Frontend**: 原生 HTML/CSS/JavaScript + Tailwind CSS (CDN)
- **Containerization**: Docker Compose

## 🚀 启动指南 (How to Run)
1. 确保已安装 Docker 和 Docker Desktop。
2. 在项目根目录执行：
   ```bash
   docker compose up --build
   ```
3. 等待容器启动完成。

## 🔗 服务地址 (Services)
- **前端页面**: [http://localhost:31008](http://localhost:31008)
- **后端 API**: [http://localhost:41008/api](http://localhost:41008/api)
- **数据库**: SQLite (位于容器内 `/app/instance/blog.db`)

## 🧪 测试账号
- **管理员**: `admin` / `123456`
- **普通用户**: 请通过页面自助注册。

## 🌟 特色功能 (8选3)
1. **文章阅读量统计 (Feature 3)**:
   - 自动识别非作者访问并计数。
   - 首页显示热门文章排行（前5名）。
   - 自定义显示格式："99 views"。
2. **夜间模式切换 (Feature 4)**:
   - 全局主题切换，支持持久化存储。
   - 自定义 Slate-Blue 深色内核，保护视力。
3. **文章分页展示 (Feature 7)**:
   - 每页固定展示 5 篇文章。
   - 包含“上一页/下一页/总页数”导航。
   - 当前页码高亮显示。

## 🛡️ 工程亮点
- **零 Alert 设计**: 所有交互均采用自定义 UI (Toast & Deletion Modal)。
- **安全加固**: 密码使用 PBKDF2 强哈希存储。
- **响应式设计**: 完美适配移动端与桌面端。
- **自动播种**: 项目启动即附带演示数据，拒绝“空库”交付。
