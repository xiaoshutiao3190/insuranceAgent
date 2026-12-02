# insuranceAgent

跟学黑马保险顾问 Agent 项目，记录 FastAPI 后端、会话管理、知识库检索和 LangGraph 编排。

## 本地目录

将课程资料解压至本仓库的 Code 目录。Code 是本地课程资料目录。

- Code/课前代码/hm-insurance/deploy 提供 Compose 配置和 PostgreSQL 初始化 SQL。
- Code/课前代码/hm-insurance/frontend 提供 React 保险商城和对话页面。
- Code/课前代码/robot 是独立的 Docker 部署示例。
- Code/课前代码/resources 是文档解析练习材料。
- Code/agent-service、Code/deploy 和 Code/frontend 是完整项目的后端、部署配置和前端，供后续章节对照。

## 在 Windows 上启动课前环境

打开 Docker Desktop，等引擎就绪。在仓库根目录运行：

~~~powershell
docker compose -p insurance-agent -f ".\Code\课前代码\hm-insurance\deploy\docker-compose.yml" -f ".\compose.local.yml" up -d postgres --wait
docker compose -p insurance-agent -f ".\Code\课前代码\hm-insurance\deploy\docker-compose.yml" -f ".\compose.local.yml" ps
~~~

PostgreSQL 默认监听 127.0.0.1:5432。首次创建数据库卷时，容器会运行课程提供的初始化 SQL。compose.local.yml 把课程服务的宿主机端口绑定到 127.0.0.1。学到 Milvus 时，同一条 up 命令去掉 postgres 可以启动全部基础设施。

另开一个 PowerShell，在仓库根目录运行：

~~~powershell
Set-Location -LiteralPath '.\Code\课前代码\hm-insurance\frontend'
npm ci
npm run dev -- --host 127.0.0.1
~~~

打开 http://127.0.0.1:5173。Vite 会将 /api 请求转发至 127.0.0.1:8001。课前包含前端和基础设施，商品数据、会话及对话接口要等 FastAPI 后端启动后才可验证。
