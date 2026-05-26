# MyKnowledge — 企业知识库平台

企业级知识库管理平台，支持**问答型知识库**和**文档型知识库**。提供语义检索、关键字检索和混合检索能力。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 19 + TypeScript 6 + Vite 8 |
| 后端 | Python 3.12 + FastAPI |
| 关系数据库 | MySQL 8.0 |
| 向量数据库 | Weaviate 1.27 |
| Embedding | 阿里云 DashScope (text-embedding-v3) |
| 中文分词 | jieba |
| 文档解析 | pypdf / python-docx / BeautifulSoup |
| 缓存 | Redis 7 (预留) |
| 部署 | Docker Compose |

## 功能特性

- **知识库管理** — 创建/编辑/删除，支持问答型和文档型
- **问答对管理** — 单条增删改查 + CSV 批量导入，分类/标签
- **文档管理** — 上传 PDF/TXT/MD/DOCX/HTML，自动解析分块向量化
- **语义检索** — DashScope embedding + Weaviate 近邻搜索
- **关键字检索** — jieba 中文分词 + Weaviate BM25
- **混合检索** — 语义 + 关键字加权融合
- **搜索结果高亮** — 前端关键词高亮展示
- **JWT 认证** — Bearer Token 登录/鉴权

## 环境要求

- Python 3.12+
- Node.js 22+
- MySQL 8.0
- Docker & Docker Compose (用于 Weaviate + Redis)

## 快速启动

### 1. 创建数据库

```sql
CREATE DATABASE my_knowledge DEFAULT CHARACTER SET utf8mb4;
CREATE USER 'myknowledge'@'%' IDENTIFIED BY 'your-password';
GRANT ALL PRIVILEGES ON my_knowledge.* TO 'myknowledge'@'%';
FLUSH PRIVILEGES;
```

### 2. 启动基础设施

```bash
docker compose up -d
```

### 3. 配置后端

```bash
cd backend
cp .env.example .env
# 编辑 .env 填入 DashScope API Key
```

### 4. 安装依赖并启动

```bash
# 后端
cd backend
python -m venv .venv
source .venv/Scripts/activate  # Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

前端访问: `http://localhost:5173`
后端 API: `http://localhost:8000`
Swagger 文档: `http://localhost:8000/docs`

### 登录凭据

默认用户名密码通过环境变量 `ADMIN_USERNAME` / `ADMIN_PASSWORD` 配置，详见 `.env.example`。

## API 参考

所有接口（除登录和健康检查外）需携带 `Authorization: Bearer <token>` 请求头。

### 认证

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/auth/login` | 登录，返回 JWT Token |
| POST | `/api/v1/auth/logout` | 登出 |

### 知识库

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/knowledge-bases` | 列表 (支持 `skip`, `limit`, `search`) |
| POST | `/api/v1/knowledge-bases` | 创建 (`name`, `description`, `icon`, `kb_type`) |
| GET | `/api/v1/knowledge-bases/{id}` | 详情 |
| PUT | `/api/v1/knowledge-bases/{id}` | 更新 |
| DELETE | `/api/v1/knowledge-bases/{id}` | 删除 |
| POST | `/api/v1/knowledge-bases/{id}/reindex` | 重建全部问答对向量索引 |

### 问答对

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/kb/{kb_id}/qa-pairs` | 列表 (支持 `search`, `category`, `skip`, `limit`) |
| POST | `/api/v1/kb/{kb_id}/qa-pairs` | 单条创建 |
| GET | `/api/v1/kb/{kb_id}/qa-pairs/{id}` | 单个详情 |
| PUT | `/api/v1/kb/{kb_id}/qa-pairs/{id}` | 更新 |
| DELETE | `/api/v1/kb/{kb_id}/qa-pairs/{id}` | 删除 |
| POST | `/api/v1/kb/{kb_id}/qa-pairs/batch` | CSV 批量导入 (multipart) |

### 文档

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/kb/{kb_id}/documents` | 列表 (支持 `skip`, `limit`) |
| POST | `/api/v1/kb/{kb_id}/documents` | 上传文档 (multipart, 支持 pdf/txt/md/docx/html) |
| GET | `/api/v1/kb/{kb_id}/documents/{id}` | 详情 + 分块列表 |
| DELETE | `/api/v1/kb/{kb_id}/documents/{id}` | 删除文档及向量 |
| POST | `/api/v1/kb/{kb_id}/documents/{id}/reprocess` | 重新解析分块向量化 |

### 检索

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/kb/{kb_id}/search` | 知识库内检索 (`{ query, mode, top_k }`) |
| POST | `/api/v1/search` | 全局检索 (`{ query, kb_ids?, mode, top_k }`) |

检索模式 `mode`: `"semantic"` 语义 \| `"keyword"` 关键字 \| `"hybrid"` 混合 (默认)

### 健康检查

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DEBUG` | `true` | 调试模式 |
| `MYSQL_HOST` | `localhost` | MySQL 地址 |
| `MYSQL_PORT` | `3306` | MySQL 端口 |
| `MYSQL_USER` | `myknowledge` | MySQL 用户 |
| `MYSQL_PASSWORD` | (无) | MySQL 密码 |
| `MYSQL_DATABASE` | `my_knowledge` | MySQL 数据库名 |
| `WEAVIATE_URL` | `http://localhost:9199` | Weaviate HTTP |
| `WEAVIATE_GRPC_PORT` | `50051` | Weaviate gRPC |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接 |
| `JWT_SECRET` | (无) | JWT 签名密钥，生产环境务必修改 |
| `JWT_ALGORITHM` | `HS256` | JWT 算法 |
| `JWT_EXPIRE_MINUTES` | `1440` | Token 过期时间 |
| `DASHSCOPE_API_KEY` | (空) | 阿里云 DashScope API Key |
| `EMBEDDING_MODEL` | `text-embedding-v3` | Embedding 模型 |
| `ADMIN_USERNAME` | (无) | 管理员用户名 |
| `ADMIN_PASSWORD` | (无) | 管理员密码 |
| `STORAGE_PATH` | `./storage` | 文档文件存储目录 |

## 项目结构

```
my_knowledge/
├── frontend/                 # React 前端
│   └── src/
│       ├── api/              # Axios 请求层
│       ├── components/       # 通用组件 (15 个)
│       ├── pages/            # 页面 (Login, Home, KBDetail, KBForm)
│       ├── stores/           # 认证状态管理
│       ├── types/            # TypeScript 类型
│       └── utils/            # 工具函数
├── backend/                  # Python 后端
│   └── app/
│       ├── api/              # 路由 (auth, knowledge_base, qa_pair, document, search)
│       ├── core/             # 配置, 数据库, 安全, 依赖注入, 异常
│       ├── models/           # SQLAlchemy 模型 (KB, QA, Document, DocumentChunk)
│       ├── schemas/          # Pydantic 校验
│       ├── services/         # 业务逻辑 (kb, qa, document, vector_index, document_index)
│       ├── embeddings/       # DashScope Embedding 封装
│       ├── weaviate/         # Weaviate 客户端 + Schema
│       └── utils/            # jieba 分词器
├── docker-compose.yml        # Weaviate + Redis
└── README.md
```

## 中文检索架构

中文关键字检索的核心挑战是 Weaviate 默认 `word` tokenizer 无法识别中文词边界。本项目的解决方案：

1. **入库时**: jieba 对文本内容分词 → 空格连接的词序列 → 存入 `search_text` 字段
2. **检索时**: jieba 对用户查询分词 → 送 Weaviate BM25 检索 `search_text` 字段
3. **回显时**: 原文字段保持原始文本，无多余空格

此方案无需启用 Weaviate GSE contextionary 模块 (`ENABLE_MODULES: "none"` 即可)，避免 contextionary 启动失败问题。

## 开发阶段

| 阶段 | 内容 | 状态 |
|------|------|------|
| 1 | 基础设施 + 登录 | 已完成 |
| 2 | 知识库 CRUD | 已完成 |
| 3 | 问答对管理 | 已完成 |
| 4 | 向量化与检索 | 已完成 |
| 5 | 优化与测试 (46 tests) | 已完成 |
| 6 | 文档型知识库 | 已完成 |
| 7 | RAG 问答合成 | 计划中 |

## License

MIT
