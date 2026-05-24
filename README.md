# MyKnowledge — 企业知识库管理平台

企业级知识库管理平台，支持问答型知识库的创建、管理、语义检索与关键字检索，以卡片形式呈现。二期将扩展文档型知识库与 RAG 问答。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Vite |
| 后端 | Python 3.12 + FastAPI |
| 关系数据库 | MySQL 8.0 |
| 向量数据库 | Weaviate 1.27 |
| 中文分词 | jieba（预处理 BM25 索引文本） |
| Embedding | 阿里云 DashScope (text-embedding-v3) |
| 缓存 | Redis 7 |
| 部署 | Docker Compose |

## 功能

- **用户认证** — JWT 登录/登出，路由守卫，API 认证中间件
- **知识库管理** — 创建/编辑/删除知识库，卡片式列表展示
- **问答对管理** — 单条添加、编辑、删除，CSV 批量导入，分类/标签
- **向量化存储** — 问答内容自动 Embedding 存入 Weaviate
- **语义检索** — 基于余弦相似度的近邻搜索
- **关键字检索** — 基于 jieba 分词 + Weaviate BM25 的中文关键词搜索
- **混合检索** — 语义 + 关键字加权融合
- **索引重建** — 支持知识库全量问答对重建向量索引

## 环境要求

- Python >= 3.12
- Node.js >= 22
- MySQL 8.0
- Docker & Docker Compose（用于启动 Weaviate / Redis）

## 快速启动

### 1. 创建数据库 & 用户

使用 MySQL root 账号执行：

```sql
CREATE DATABASE IF NOT EXISTS my_knowledge
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'myknowledge'@'localhost' IDENTIFIED BY 'MyKnow@123456';
CREATE USER IF NOT EXISTS 'myknowledge'@'127.0.0.1' IDENTIFIED BY 'MyKnow@123456';

GRANT ALL PRIVILEGES ON my_knowledge.* TO 'myknowledge'@'localhost';
GRANT ALL PRIVILEGES ON my_knowledge.* TO 'myknowledge'@'127.0.0.1';

FLUSH PRIVILEGES;
```

### 2. 启动基础设施服务

```bash
docker compose up -d weaviate redis
```

### 3. 后端配置

```bash
cd backend

# 复制环境变量模板，按需修改
cp .env.example .env

# 安装依赖
pip install -r requirements.txt

# 数据库迁移
alembic upgrade head

# 启动后端 (http://localhost:8000)
uvicorn app.main:app --reload --port 8000
```

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

### 5. 登录

访问 http://localhost:5173

| 用户名 | 密码 |
|--------|------|
| admin | 1234 |

## API 端点

### 认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/auth/login` | 登录 |
| POST | `/api/v1/auth/logout` | 登出 |

### 知识库（需认证）
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/knowledge-bases` | 列表（分页、搜索） |
| POST | `/api/v1/knowledge-bases` | 创建 |
| GET | `/api/v1/knowledge-bases/:id` | 详情 |
| PUT | `/api/v1/knowledge-bases/:id` | 更新 |
| DELETE | `/api/v1/knowledge-bases/:id` | 删除 |
| POST | `/api/v1/knowledge-bases/:id/reindex` | 全量重建向量索引 |

### 问答对（需认证）
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/kb/:kb_id/qa-pairs` | 列表（分页、搜索、分类过滤） |
| POST | `/api/v1/kb/:kb_id/qa-pairs` | 创建（自动向量化） |
| POST | `/api/v1/kb/:kb_id/qa-pairs/batch` | CSV 批量导入 |
| PUT | `/api/v1/kb/:kb_id/qa-pairs/:id` | 更新（自动重向量化） |
| DELETE | `/api/v1/kb/:kb_id/qa-pairs/:id` | 删除 |

### 检索（需认证）
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/kb/:kb_id/search` | 知识库内检索（semantic/keyword/hybrid） |
| POST | `/api/v1/search` | 跨知识库全局检索 |

## 项目结构

```
my_knowledge/
├── frontend/                  # React 前端
│   └── src/
│       ├── api/               # HTTP 请求层 (axios)
│       ├── components/        # 通用组件 (QAPairForm, SearchBar, BatchImport...)
│       ├── pages/             # 页面 (Login, Home, KBDetail, KBEdit...)
│       └── types/             # TypeScript 类型定义
├── backend/                   # Python 后端
│   ├── app/
│   │   ├── api/               # 路由 (auth, knowledge_base, qa_pair, search)
│   │   ├── core/              # 配置、数据库、JWT、依赖注入
│   │   ├── models/            # SQLAlchemy 模型
│   │   ├── schemas/           # Pydantic 校验
│   │   ├── services/          # 业务逻辑 (knowledge_base, qa_pair, vector_index)
│   │   ├── utils/             # 工具 (jieba 分词)
│   │   ├── weaviate/          # Weaviate 客户端 & schema 管理
│   │   └── embeddings/        # LlamaIndex DashScope Embedding 封装
│   ├── alembic/               # 数据库迁移
│   ├── tests/
│   ├── .env.example           # 环境变量模板
│   └── requirements.txt
├── docker-compose.yml         # Weaviate + Redis 容器编排
├── .gitignore
├── .gitattributes
├── CLAUDE.md                  # 开发规划文档
└── README.md
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DEBUG` | 调试模式 | `true` |
| `MYSQL_HOST` | MySQL 主机 | `localhost` |
| `MYSQL_PORT` | MySQL 端口 | `3306` |
| `MYSQL_USER` | MySQL 用户 | `myknowledge` |
| `MYSQL_PASSWORD` | MySQL 密码 | — |
| `MYSQL_DATABASE` | MySQL 数据库 | `my_knowledge` |
| `WEAVIATE_URL` | Weaviate HTTP 地址 | `http://localhost:9199` |
| `WEAVIATE_GRPC_PORT` | Weaviate gRPC 端口 | `50051` |
| `REDIS_URL` | Redis 连接地址 | `redis://localhost:6379/0` |
| `JWT_SECRET` | JWT 签名密钥 | — |
| `DASHSCOPE_API_KEY` | 阿里云 DashScope API Key | — |
| `EMBEDDING_MODEL` | Embedding 模型名 | `text-embedding-v3` |

## 中文关键字检索

Weaviate 默认的 `word` tokenizer 无法处理中文分词。本项目采用 **jieba 预处理 + Weaviate 标准 BM25** 方案：

1. 入库时 jieba 对问答内容分词，存入独立的 `search_text` 字段
2. 搜索时对查询词同样进行 jieba 分词
3. Weaviate BM25 对分词后的文本建立倒排索引

原始 `question` / `answer` 字段保持原样，回显内容不被影响。

## 开发阶段

- [x] 阶段 1 — 基础设施搭建 + 登录
- [x] 阶段 2 — 知识库 CRUD
- [x] 阶段 3 — 问答对管理
- [x] 阶段 4 — 向量化与检索
- [ ] 阶段 5 — 优化与测试
