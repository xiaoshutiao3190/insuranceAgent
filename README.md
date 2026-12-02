# InsuranceAgent

跟学黑马保险顾问 Agent 项目，记录 FastAPI 后端、会话管理、知识库检索和 LangGraph 编排。仓库包含课前代码和完整课程项目，便于换电脑后继续学习。

## 目录结构

- `Code/课前代码/hm-insurance`：课前保险商城与对话页面，以及 PostgreSQL 初始化和 Compose 配置。
- `Code/课前代码/robot`：课程附带的独立部署示例。
- `Code/课前代码/resources`：文档解析练习材料。
- `Code/完整项目/agent-service`：完整项目的 FastAPI 后端、Agent 代码、学习 Notebook 和 Python 依赖配置。
- `Code/完整项目/deploy`：完整项目所需的 Docker Compose、数据库初始化脚本和 Milvus 配置。
- `Code/完整项目/frontend`：完整项目的前端源码和构建配置。

## 在 Windows 上启动课前环境

先打开 Docker Desktop 并等待引擎就绪。在仓库根目录运行：

```powershell
docker compose -p insurance-agent -f ".\Code\课前代码\hm-insurance\deploy\docker-compose.yml" -f ".\compose.local.yml" up -d postgres --wait
docker compose -p insurance-agent -f ".\Code\课前代码\hm-insurance\deploy\docker-compose.yml" -f ".\compose.local.yml" ps
```

PostgreSQL 默认监听 `127.0.0.1:5432`。首次创建数据库卷时，容器会运行课程提供的初始化 SQL。学到 Milvus 时，可以通过课程 Compose 配置启动其他基础设施。

另开一个 PowerShell，在仓库根目录运行：

```powershell
Set-Location -LiteralPath '.\Code\课前代码\hm-insurance\frontend'
npm ci
npm run dev -- --host 127.0.0.1
```

打开 `http://127.0.0.1:5173`。Vite 会将 `/api` 请求转发至 `127.0.0.1:8001`。课前目录包含前端和基础设施；商品、会话及对话接口需要 FastAPI 后端启动后才能验证。

## 换电脑继续开发

在新电脑安装 Git、Docker Desktop、Node.js 和课程项目所需的 Python 环境后，在 PowerShell 中克隆仓库：

```powershell
git clone https://github.com/xiaoshutiao3190/insuranceAgent.git
Set-Location -LiteralPath '.\insuranceAgent'
```

前端依赖不放在仓库中，进入对应 `frontend` 目录后运行 `npm ci` 即可恢复。
