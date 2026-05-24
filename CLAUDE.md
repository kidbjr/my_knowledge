# 企业知识库平台 (Enterprise Knowledge Base)

## 项目概述

企业级知识库管理平台，一期聚焦问答型知识库，后续扩展文档型知识库。支持知识库的创建、管理、向量化存储，以及语义检索和关键字检索。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React 18 + TypeScript | 单页应用，卡片式布局 |
| 后端 | Python + FastAPI | RESTful API，异步支持 |
| 关系数据库 | MySQL 8.0 | 知识库元数据、文档信息、用户/权限 |
| 向量数据库 | Weaviate | 文本向量存储，语义+关键字混合检索 |
| 向量化框架 | LlamaIndex | Embedding 封装 + 二期 RAG 检索引擎 |
| Embedding | 阿里云 DashScope (text-embedding-v3) | 文本向量化 |
| 缓存 | Redis | 会话缓存、热点数据 |
| 部署 | Docker Compose | 一体化部署 |

## 目录结构规划

```
my_knowledge/
├── frontend/          # React 前端
│   ├── src/
│   │   ├── components/    # 通用组件
│   │   ├── pages/         # 页面
│   │   ├── hooks/         # 自定义 hooks
│   │   ├── api/           # API 请求层
│   │   ├── stores/        # 状态管理
│   │   └── types/         # TypeScript 类型
│   └── ...
├── backend/           # Python 后端
│   ├── app/
│   │   ├── api/           # 路由 & 接口
│   │   ├── core/          # 配置、依赖注入
│   │   ├── models/        # SQLAlchemy 模型
│   │   ├── schemas/       # Pydantic 校验
│   │   ├── services/      # 业务逻辑
│   │   ├── weaviate/      # Weaviate 原生客户端封装
│   │   └── embeddings/    # LlamaIndex Embedding 封装
│   ├── tests/
│   └── ...
├── docker-compose.yml
└── CLAUDE.md
```

## 一期功能范围 (问答型知识库)

### 0. 用户认证
- 简单登录（一期硬编码账号: admin / 1234）
- JWT Token 签发与验证
- 前端登录页 + 路由守卫
- 后端 API 认证中间件（除登录接口外均需校验）

### 1. 知识库管理
- 创建知识库（名称、描述、封面/图标）
- 编辑知识库信息
- 删除知识库
- 知识库列表（卡片式展示）

### 2. 问答对管理
- 单条添加问答对
- 批量导入（CSV/Excel）
- 编辑/删除问答对
- 问答对分类/标签

### 3. 向量化与检索
- 问答内容自动向量化存储至 Weaviate
- 语义检索：基于自然语言问题匹配相似问答
- 关键字检索：基于 BM25 或关键字分词匹配
- 混合检索：语义 + 关键字加权融合

### 4. 基础交互
- 检索输入框（类似搜索体验）
- 匹配结果列表展示
- 卡片点击进入知识库详情
- 知识库内浏览/搜索

## 核心数据模型 (ER 概要)

```
KnowledgeBase (知识库)
  - id, name, description, icon, type(qa|doc), status
  - created_at, updated_at
  ↓ 1:N
QAPair (问答对)
  - id, kb_id, question, answer, tags, category
  - embedding_id (关联 Weaviate)
  - created_at, updated_at
  ↓ 1:N (二期)
Document (文档)
  - id, kb_id, title, content/url, status
  - chunk_count
  - created_at, updated_at
```

## Weaviate Schema 设计 (概要)

```
Class: KBEntry
  - kb_id: uuid (关联 MySQL knowledge_base.id)
  - type: "qa" | "document_chunk"
  - content: text (向量化的源文本)
  - question: text (问答型的问题文本)
  - answer: text (问答型的答案文本)
  - metadata: JSON (标签、分类等)
  - vector: 通过阿里云 DashScope embedding API 生成后传入
```

- 应用层调用 DashScope API 生成向量，写入 Weaviate 时直接传入 vector 字段
- 启用 `BM25` 做关键字评分
- `hybrid` 搜索融合两种评分

## API 设计概要

```
# 认证
POST /api/v1/auth/login       # 登录 → { username, password } → { access_token }
POST /api/v1/auth/logout      # 登出

# 知识库 (以下接口需带 Authorization: Bearer <token>)
GET    /api/v1/knowledge-bases        # 列表（支持分页、搜索）
POST   /api/v1/knowledge-bases        # 创建
GET    /api/v1/knowledge-bases/{id}   # 详情
PUT    /api/v1/knowledge-bases/{id}   # 更新
DELETE /api/v1/knowledge-bases/{id}   # 删除

# 问答对
GET    /api/v1/kb/{kb_id}/qa-pairs       # 列表
POST   /api/v1/kb/{kb_id}/qa-pairs       # 创建
POST   /api/v1/kb/{kb_id}/qa-pairs/batch # 批量导入
PUT    /api/v1/kb/{kb_id}/qa-pairs/{id}  # 更新
DELETE /api/v1/kb/{kb_id}/qa-pairs/{id}  # 删除

# 检索
POST /api/v1/kb/{kb_id}/search       # 在指定知识库检索
  → { query, mode: "semantic"|"keyword"|"hybrid", top_k }

POST /api/v1/search                  # 全局跨知识库检索
  → { query, kb_ids?, mode, top_k }
```

## 前端页面与组件

### 页面
| 路由 | 页面 | 说明 |
|------|------|------|
| `/login` | 登录页 | 用户名/密码登录 |
| `/` | 首页/仪表盘 | 全局搜索入口 + 知识库卡片墙 |
| `/kb/:id` | 知识库详情 | 问答列表 + 知识库内搜索 |
| `/kb/:id/manage` | 知识库管理 | 编辑信息、管理问答对 |
| `/kb/create` | 创建知识库 | 表单页 |

### 核心组件
- `AuthGuard` — 路由守卫，未登录跳转 `/login`
- `LoginForm` — 登录表单
- `KBCard` — 知识库卡片
- `SearchBar` — 全局搜索栏（支持搜索模式切换）
- `QAPairList` — 问答对列表
- `QAPairForm` — 问答对编辑表单
- `BatchImport` — 批量导入组件
- `SearchResults` — 搜索结果展示

## 开发阶段规划

### 阶段 1: 基础设施搭建 + 登录
- [ ] 初始化前端项目 (Vite + React + TypeScript)
- [ ] 初始化后端项目 (FastAPI + SQLAlchemy + Alembic)
- [ ] Docker Compose 编排 MySQL + Weaviate + Redis
- [ ] 基础配置、日志、异常处理
- [ ] 数据库模型建立 + 初始迁移
- [ ] 后端登录 API (JWT 签发，硬编码 admin/1234)
- [ ] 后端认证中间件 (依赖注入 get_current_user)
- [ ] 前端登录页面 + 路由守卫
- [ ] 前端 Token 存储 (localStorage) + axios 拦截器

### 阶段 2: 知识库 CRUD
- [ ] 知识库创建/编辑/删除 API
- [ ] 知识库列表/详情 API
- [ ] 前端卡片组件 + 知识库列表页
- [ ] 前端创建/编辑知识库表单

### 阶段 3: 问答对管理
- [ ] 问答对 CRUD API
- [ ] 批量导入 API (CSV 解析)
- [ ] 前端问答对列表 + 编辑 UI
- [ ] 前端批量导入 UI

### 阶段 4: 向量化与检索

**分层策略:** Embedding 层用 LlamaIndex 工具类，存储/检索层保持 Weaviate 原生客户端，二期文档场景再拉入 LlamaIndex 检索引擎。

| 层级 | 工具 | 说明 |
|------|------|------|
| Embedding | LlamaIndex `DashScopeEmbedding` | 封装重试、批量、限流 |
| 向量写入 | `weaviate-client` 原生 | 直接高效，避免抽象 |
| 一期检索 | `weaviate-client` 原生 `hybrid` | BM25 + 向量加权融合 |
| 二期 RAG | LlamaIndex + `WeaviateVectorStore` | 文档索引、检索合成 |

- [ ] DashScopeEmbedding 封装 (基于 LlamaIndex)
- [ ] Weaviate schema 初始化 + 客户端封装 (`weaviate-client` 原生)
- [ ] QA 入库自动向量化 (DashScope API → weaviate 原生写入)
- [ ] 语义检索 API (weaviate `nearText`)
- [ ] 关键字检索 API (weaviate `bm25`)
- [ ] 混合检索 API (weaviate `hybrid`)
- [ ] 前端搜索组件 + 结果展示

### 阶段 5: 优化与测试
- [ ] 检索结果高亮
- [ ] 分页与懒加载
- [ ] 单元测试 + 集成测试
- [ ] 错误处理与边界情况
- [ ] 性能优化（索引、缓存）

## 二期展望 (文档型知识库)

- LlamaIndex 检索引擎 (`VectorStoreIndex` + `WeaviateVectorStore`)
- 文档自动分段 (LlamaIndex `IngestionPipeline` / node parser)
- 分块向量化 + 上下文关联
- 基于文档的 RAG 问答 (LlamaIndex `QueryEngine` + 自定义 prompt)
- 文档预览与在线编辑
- 权限系统（角色/用户/团队）
- 知识库关联与引用

## 开发约定

- Python: 类型注解 + docstring
- React: 函数组件 + hooks，避免 class 组件
- API: RESTful 风格，统一 JSON 响应格式 `{ code, data, message }`
- Git: feat/fix/chore 分支命名，commit 前确保类型检查通过
- 先在 `dev` 分支开发，一期完成后合并 `main`
