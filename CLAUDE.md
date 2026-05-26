# 企业知识库平台 (MyKnowledge)

## 项目概述

企业级知识库管理平台，支持问答型知识库和文档型知识库。一期已完成问答型知识库的全部功能，二期已完成文档型知识库的基础设施（文档上传、解析、分块、向量化、检索）。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React 19 + TypeScript 6 + Vite 8 | 单页应用，卡片式布局 |
| 后端 | Python 3.12 + FastAPI 0.115 | RESTful API，异步支持 |
| 关系数据库 | MySQL 8.0 | 知识库、问答对、文档元数据 |
| 向量数据库 | Weaviate 1.27 | 文本向量存储，语义+关键字混合检索 |
| Embedding | 阿里云 DashScope (text-embedding-v3) | 文本向量化，LlamaIndex 封装 |
| 中文分词 | jieba | 预处理分词，写入 Weaviate BM25 专用字段 |
| 文档分块 | LlamaIndex SentenceSplitter | chunk_size=512, overlap=50 |
| 缓存 | Redis 7 | 会话缓存（预留，当前未使用） |
| 部署 | Docker Compose | Weaviate + Redis 容器化 |

## 目录结构

```
my_knowledge/
├── frontend/                    # React 前端
│   ├── src/
│   │   ├── api/                 # Axios API 请求层
│   │   ├── components/          # 通用组件
│   │   ├── pages/               # 页面组件
│   │   ├── stores/              # React Context 状态管理
│   │   ├── types/               # TypeScript 类型定义
│   │   └── utils/               # 工具函数 (highlight)
│   └── ...
├── backend/                     # Python 后端
│   ├── app/
│   │   ├── api/                 # FastAPI 路由
│   │   ├── core/                # 配置、依赖注入、异常、安全
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   ├── schemas/             # Pydantic 校验/序列化
│   │   ├── services/            # 业务逻辑层
│   │   ├── embeddings/          # DashScope Embedding 封装
│   │   ├── weaviate/            # Weaviate 客户端与 Schema
│   │   └── utils/               # 工具 (jieba 分词器)
│   ├── alembic/                 # 数据库迁移
│   ├── tests/                   # pytest 测试
│   ├── storage/                 # 文档文件存储 (gitignored)
│   └── ...
├── docker-compose.yml
├── CLAUDE.md
└── README.md
```

## 当前功能范围

### 0. 用户认证
- 硬编码账号（一期简化，通过环境变量 ADMIN_USERNAME / ADMIN_PASSWORD 配置）
- JWT Token 签发与验证 (python-jose)
- 前端登录页 + AuthGuard 路由守卫
- Bearer Token 通过 FastAPI `HTTPBearer` 依赖注入校验

### 1. 知识库管理
- 创建知识库（名称、描述、图标、类型: qa | doc）
- 编辑/删除知识库
- 知识库列表（卡片式，支持搜索和分页）
- QA 知识库支持重建向量索引

### 2. 问答对管理（QA 型知识库）
- 单条添加/编辑/删除问答对（Modal 弹窗）
- 批量导入 CSV
- 分类/标签
- 自动向量化写入 Weaviate（创建时异步索引）

### 3. 文档管理（文档型知识库）
- 上传文档（PDF / TXT / Markdown / DOCX / HTML）
- 自动解析提取纯文本
- LlamaIndex SentenceSplitter 智能分块
- 批量向量化写入 Weaviate DocumentChunk collection
- 文档列表（表格展示：名称、类型、大小、分块数、状态）
- 删除文档（清理文件 + 向量 + DB 记录）
- 重新处理文档

### 4. 向量化与检索
- 语义检索：DashScope embedding → Weaviate nearVector
- 关键字检索：jieba 分词 → Weaviate BM25 (search_text 字段)
- 混合检索：语义 + 关键字加权融合 (alpha=0.5, RELATIVE_SCORE)
- 知识库内搜索 + 全局跨知识库搜索
- QA 结果和文档块结果统一返回，按 score 排序

### 5. 前端交互
- 首页：全局搜索入口 + 知识库卡片墙 + 分页
- 知识库详情：根据 kb_type 切换 QA 列表 / 文档列表
- 搜索高亮（关键词 mark 标签）
- 拖拽/点击上传文档
- 向量检索面板（语义/关键字/混合模式切换）

## 数据模型 (ER)

```
KnowledgeBase (知识库)
  ├─ id CHAR(36) PK
  ├─ name VARCHAR(200)
  ├─ description TEXT?
  ├─ icon VARCHAR(500)?
  ├─ kb_type VARCHAR(20) "qa" | "doc"
  ├─ status VARCHAR(20) "active" | "archived"
  ├─ created_at, updated_at
  │
  ├── 1:N → QAPair (问答对)
  │          ├─ id CHAR(36) PK
  │          ├─ kb_id CHAR(36) FK → knowledge_base ON DELETE CASCADE
  │          ├─ question TEXT, answer TEXT
  │          ├─ tags VARCHAR(500)?, category VARCHAR(100)?
  │          ├─ embedding_id VARCHAR(200)? (Weaviate UUID)
  │          ├─ created_at, updated_at
  │          └─ INDEX: kb_id, category, updated_at
  │
  └── 1:N → Document (文档)
             ├─ id CHAR(36) PK
             ├─ kb_id CHAR(36) FK → knowledge_base ON DELETE CASCADE
             ├─ title VARCHAR(500), file_name VARCHAR(500)
             ├─ file_type VARCHAR(20) (pdf/txt/md/docx/html)
             ├─ file_size BIGINT, file_path VARCHAR(1000)?
             ├─ content TEXT? (抽取全文), status VARCHAR(20) (processing/ready/error)
             ├─ chunk_count INT
             ├─ created_at, updated_at
             │
             └── 1:N → DocumentChunk (文档分块)
                        ├─ id CHAR(36) PK
                        ├─ document_id CHAR(36) FK → document ON DELETE CASCADE
                        ├─ chunk_index INT
                        ├─ content TEXT
                        ├─ embedding_id VARCHAR(200)? (Weaviate UUID)
                        ├─ token_count INT
                        └─ INDEX: document_id, embedding_id
```

## Weaviate Schema

### KBEntry (问答对向量)

| 属性 | 类型 | 说明 |
|------|------|------|
| kb_id | UUID | 关联知识库 |
| qa_pair_id | UUID | 关联 MySQL qa_pair |
| type | TEXT | 固定 "qa" |
| content | TEXT | question + answer 原文 (vectorized) |
| question | TEXT | 原始问题 |
| answer | TEXT | 原始答案 |
| search_text | TEXT | jieba 分词后文本 (BM25 indexed) |
| tags | TEXT | 标签 (skip_vectorization) |
| category | TEXT | 分类 (skip_vectorization) |

### DocumentChunk (文档块向量)

| 属性 | 类型 | 说明 |
|------|------|------|
| document_id | UUID | 关联 MySQL document |
| kb_id | UUID | 关联知识库 |
| chunk_index | INT | 分块序号 |
| content | TEXT | 分块原文 (vectorized) |
| search_text | TEXT | jieba 分词后文本 (BM25 indexed) |
| title | TEXT | 文档标题 (skip_vectorization) |
| file_type | TEXT | 文件类型 (skip_vectorization) |

两者均使用 HNSW 向量索引 (Cosine 距离) 和 BM25 倒排索引 (b=0.75, k1=1.2)。

## API 设计

统一响应格式: `{ code: 0, data: T, message: "ok" }`

### 认证 (无需 Token)
```
POST /api/v1/auth/login       → { username, password } → { access_token, token_type }
POST /api/v1/auth/logout      → { message: "ok" }
```

### 知识库 (需 Authorization: Bearer <token>)
```
GET    /api/v1/knowledge-bases             → { items: KB[], total }
POST   /api/v1/knowledge-bases             → KB
GET    /api/v1/knowledge-bases/{id}        → KB
PUT    /api/v1/knowledge-bases/{id}        → KB
DELETE /api/v1/knowledge-bases/{id}        → { message }
POST   /api/v1/knowledge-bases/{id}/reindex → { indexed, errors, total }
```

### 问答对 (需 Token)
```
GET    /api/v1/kb/{kb_id}/qa-pairs           → { items: QA[], total }
POST   /api/v1/kb/{kb_id}/qa-pairs           → QA
GET    /api/v1/kb/{kb_id}/qa-pairs/{id}      → QA
PUT    /api/v1/kb/{kb_id}/qa-pairs/{id}      → QA
DELETE /api/v1/kb/{kb_id}/qa-pairs/{id}      → { message }
POST   /api/v1/kb/{kb_id}/qa-pairs/batch     → { created, errors[] }
```

### 文档 (需 Token)
```
GET    /api/v1/kb/{kb_id}/documents              → { items: Doc[], total }
POST   /api/v1/kb/{kb_id}/documents              → Doc (multipart/form-data)
GET    /api/v1/kb/{kb_id}/documents/{id}         → Doc + chunks
DELETE /api/v1/kb/{kb_id}/documents/{id}         → { message }
POST   /api/v1/kb/{kb_id}/documents/{id}/reprocess → Doc
```

### 检索 (需 Token)
```
POST /api/v1/kb/{kb_id}/search  → { query, mode, top_k }          → { items: SearchResult[], total }
POST /api/v1/search             → { query, kb_ids?, mode, top_k } → { items: SearchResult[], total }
```

SearchResult 统一格式: `{ type: "qa"|"document_chunk", score, match_type, kb_id, kb_name, ...类型特定字段 }`

### 健康检查 (无需 Token)
```
GET /api/health → { status: "ok" }
```

## Embedding 与搜索架构

```
用户查询 ─→ [前端 SearchBar]
              │
              ├─ semantic  ─→ DashScope get_embedding(query) ─→ Weaviate nearVector
              ├─ keyword   ─→ jieba tokenize(query)          ─→ Weaviate BM25 (search_text)
              └─ hybrid    ─→ 两者结合                         ─→ Weaviate hybrid (alpha=0.5)
              │
              ↓
        Weaviate KBEntry (QA) + DocumentChunk (文档块)
              │
              ↓
        _merge_results: 统一排序, 取 top_k
              │
              ↓
        前端 SearchResults: 区分 QA/DOC 渲染
```

中文分词策略:
1. jieba 对原始文本做分词，空格连接，存入 `search_text` 字段
2. `question` / `answer` / `content` 保留原文（无空格，用于回显）
3. Weaviate 使用默认 `word` tokenizer（不需要 GSE contextionary 模块）
4. 查询时同样用 jieba 分词后送 BM25/hybrid 检索

## 前端页面与路由

| 路由 | 页面 | 说明 |
|------|------|------|
| `/login` | Login | 登录表单 |
| `/` | Home | 全局搜索 + KB 卡片墙 + 分页 |
| `/kb/create` | KBForm (create) | 创建知识库表单 |
| `/kb/:id` | KBDetail | QA 列表 / 文档列表 + 向量检索 |
| `/kb/:id/edit` | KBForm (edit) | 编辑知识库表单 |

核心组件: AuthGuard, SearchBar, SearchResults, KBCard, QAPairForm, BatchImport, DocumentList, DocumentUpload

## 开发约定

- Python: 类型注解 + Pydantic models
- React: 函数组件 + hooks, 避免 class 组件
- API: RESTful 风格, 统一 `{ code, data, message }` 响应
- 异常: 自定义 `MyKnowledgeError` 层次, 全局异常处理器捕获
- 测试数据库使用 SQLite in-memory (StaticPool)
- Weaviate / DashScope 在测试中全部 mock
- 前端改动纯增量，不动现有组件结构

## 测试

```bash
cd backend
pip install -r requirements.txt
pytest -v --cov=app --cov-report=term
```

46 个测试覆盖 API、服务、向量索引和分词器。详见 [tests/](backend/tests/)。

## 未来规划

- RAG 问答合成（DashScope LLM + 文档块 context）
- 权限系统（角色/用户/团队）
- Redis 会话缓存启用
- 文档预览与在线编辑
- 知识库关联与引用
- OSS 文件存储替代本地存储
