import { useEffect, useState, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getKB, deleteKB, reindexKB } from "../api/knowledgeBase";
import {
  listQAPairs,
  createQAPair,
  updateQAPair,
  deleteQAPair,
} from "../api/qaPair";
import { listDocuments, uploadDocument, deleteDocument, reprocessDocument } from "../api/documents";
import type { KnowledgeBase, QAPair, QAPairCreate, SearchResultItem } from "../types";
import type { Document } from "../types/document";
import { highlight } from "../utils/highlight";
import QAPairForm from "../components/QAPairForm";
import BatchImport from "../components/BatchImport";
import DocumentList from "../components/DocumentList";
import DocumentUpload from "../components/DocumentUpload";
import SearchBar from "../components/SearchBar";
import SearchResults from "../components/SearchResults";
import { searchKB } from "../api/search";

export default function KBDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [kb, setKb] = useState<KnowledgeBase | null>(null);
  const isDoc = kb?.kb_type === "doc";

  // QA state
  const [qaPairs, setQaPairs] = useState<QAPair[]>([]);
  const [qaTotal, setQaTotal] = useState(0);
  const [qasLoading, setQasLoading] = useState(false);

  // Document state
  const [documents, setDocuments] = useState<Document[]>([]);
  const [docTotal, setDocTotal] = useState(0);
  const [docsLoading, setDocsLoading] = useState(false);
  const [uploading, setUploading] = useState(false);

  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState("");

  // Search & pagination
  const [searchInput, setSearchInput] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 20;

  // QA form state
  const [editTarget, setEditTarget] = useState<QAPair | null | "create">(null);
  const [showImport, setShowImport] = useState(false);

  // Vector search state
  const [searchResults, setSearchResults] = useState<SearchResultItem[] | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchQueryText, setSearchQueryText] = useState("");
  const [showSearch, setShowSearch] = useState(false);

  const fetchKB = useCallback(async () => {
    if (!id) return;
    try {
      const kb = await getKB(id);
      setKb(kb);
    } catch {
      setError("加载知识库失败");
    }
  }, [id]);

  const fetchQAs = useCallback(async () => {
    if (!id) return;
    setQasLoading(true);
    try {
      const data = await listQAPairs(id, {
        search: searchQuery || undefined,
        skip: (page - 1) * pageSize,
        limit: pageSize,
      });
      setQaPairs(data.items);
      setQaTotal(data.total);
    } catch {
      // ignore
    } finally {
      setQasLoading(false);
    }
  }, [id, searchQuery, page]);

  const fetchDocs = useCallback(async () => {
    if (!id) return;
    setDocsLoading(true);
    try {
      const data = await listDocuments(id, {
        skip: (page - 1) * pageSize,
        limit: pageSize,
      });
      setDocuments(data.items);
      setDocTotal(data.total);
    } catch {
      // ignore
    } finally {
      setDocsLoading(false);
    }
  }, [id, page]);

  // Initial load: KB + data based on type
  useEffect(() => {
    if (!id) return;
    fetchKB().finally(() => setInitialLoading(false));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  // After kb is loaded, fetch the right data
  useEffect(() => {
    if (!kb) return;
    if (kb.kb_type === "doc") {
      fetchDocs();
    } else {
      fetchQAs();
    }
  }, [kb, fetchQAs, fetchDocs]);

  // Search/pagination refresh
  useEffect(() => {
    if (!initialLoading && kb) {
      if (kb.kb_type === "doc") {
        fetchDocs();
      } else {
        fetchQAs();
      }
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchQuery, page]);

  const handleDeleteKB = async () => {
    if (!kb || !confirm(`确定要删除知识库"${kb.name}"吗？`)) return;
    await deleteKB(kb.id);
    navigate("/");
  };

  const [reindexLoading, setReindexLoading] = useState(false);
  const handleReindex = async () => {
    if (!id || !confirm("确定要重建该知识库所有问答对的向量索引吗？")) return;
    setReindexLoading(true);
    try {
      const res = await reindexKB(id);
      alert(`重建完成：共 ${res.total} 条，成功 ${res.indexed} 条${res.errors > 0 ? `，失败 ${res.errors} 条` : ""}`);
    } catch {
      alert("重建索引失败");
    } finally {
      setReindexLoading(false);
    }
  };

  // QA handlers
  const handleSave = async (data: QAPairCreate, qaId?: string) => {
    if (!id) return;
    if (qaId) {
      await updateQAPair(id, qaId, data);
    } else {
      await createQAPair(id, data);
    }
    setEditTarget(null);
    await fetchKB();
    await fetchQAs();
  };

  const handleDelete = async (qa: QAPair) => {
    if (!id || !confirm("确定要删除这条问答对吗？")) return;
    await deleteQAPair(id, qa.id);
    await fetchKB();
    await fetchQAs();
  };

  // Document handlers
  const handleUpload = async (file: File) => {
    if (!id) return;
    setUploading(true);
    try {
      await uploadDocument(id, file);
      await fetchDocs();
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteDoc = async (doc: Document) => {
    if (!id || !confirm(`确定要删除文档"${doc.title}"吗？`)) return;
    await deleteDocument(id, doc.id);
    await fetchDocs();
  };

  const handleReprocess = async (doc: Document) => {
    if (!id || !confirm(`确定要重新处理文档"${doc.title}"吗？`)) return;
    try {
      await reprocessDocument(id, doc.id);
      await fetchDocs();
    } catch {
      alert("重新处理失败");
    }
  };

  const handleSearch = async (query: string, mode: "semantic" | "keyword" | "hybrid") => {
    if (!id) return;
    setSearchQueryText(query);
    setSearchLoading(true);
    setSearchResults(null);
    try {
      const res = await searchKB(id, query, mode);
      setSearchResults(res.items);
    } catch {
      setSearchResults([]);
    } finally {
      setSearchLoading(false);
    }
  };

  if (initialLoading) {
    return (
      <div className="detail-container">
        <p className="home-empty">加载中...</p>
      </div>
    );
  }

  if (error || !kb) {
    return (
      <div className="form-container">
        <div className="login-error">{error || "知识库不存在"}</div>
        <button className="btn-back" onClick={() => navigate("/")}>
          &larr; 返回首页
        </button>
      </div>
    );
  }

  const totalPages = Math.ceil((isDoc ? docTotal : qaTotal) / pageSize);

  return (
    <div className="detail-container">
      {/* Header */}
      <div className="form-header">
        <button className="btn-back" onClick={() => navigate("/")}>
          &larr; 返回
        </button>
        <div className="form-header-right">
          <button
            className="btn-primary"
            onClick={() => navigate(`/kb/${kb.id}/edit`)}
          >
            编辑知识库
          </button>
          <button className="btn-danger-outline" onClick={handleDeleteKB}>
            删除
          </button>
          {!isDoc && (
            <button
              className="btn-cancel"
              onClick={handleReindex}
              disabled={reindexLoading}
            >
              {reindexLoading ? "重建中..." : "重建索引"}
            </button>
          )}
        </div>
      </div>

      {/* KB Info */}
      <div className="kb-detail">
        <div className="kb-detail-header">
          {kb.icon ? (
            <img className="kb-detail-icon" src={kb.icon} alt={kb.name} />
          ) : (
            <div className="kb-detail-icon-placeholder">
              {kb.name.charAt(0).toUpperCase()}
            </div>
          )}
          <div>
            <h2>{kb.name}</h2>
            <p className="kb-detail-desc">{kb.description || "暂无描述"}</p>
          </div>
        </div>
        <div className="kb-detail-meta">
          <span>类型: {kb.kb_type === "qa" ? "问答型" : "文档型"}</span>
          <span>状态: {kb.status === "active" ? "启用" : "归档"}</span>
          <span>{isDoc ? `文档: ${docTotal} 个` : `问答对: ${kb.qa_count} 条`}</span>
          <span>
            创建时间: {new Date(kb.created_at).toLocaleDateString("zh-CN")}
          </span>
        </div>
      </div>

      {/* Content Section */}
      <div className="qa-section">
        <div className="qa-toolbar">
          <h3>{isDoc ? `文档列表 (${docTotal})` : `问答对列表 (${qaTotal})`}</h3>
          <div className="qa-toolbar-actions">
            {!isDoc && (
              <form
                className="qa-search"
                onSubmit={(e) => {
                  e.preventDefault();
                  setSearchQuery(searchInput.trim());
                  setPage(1);
                }}
              >
                <input
                  type="text"
                  placeholder="搜索问题..."
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                />
                <button type="submit" className="btn-primary" style={{ padding: "6px 14px", fontSize: 13 }}>
                  搜索
                </button>
              </form>
            )}
            <button
              className={`btn-primary ${showSearch ? "" : "btn-cancel"}`}
              onClick={() => {
                setShowSearch(!showSearch);
                if (showSearch) {
                  setSearchResults(null);
                  setSearchQueryText("");
                }
              }}
            >
              {showSearch ? "关闭检索" : "向量检索"}
            </button>
            {isDoc ? (
              <DocumentUpload onUpload={handleUpload} uploading={uploading} />
            ) : (
              <>
                <button
                  className="btn-primary"
                  onClick={() => setEditTarget("create")}
                >
                  + 新增
                </button>
                <button
                  className="btn-cancel"
                  onClick={() => setShowImport(true)}
                >
                  批量导入
                </button>
              </>
            )}
          </div>
        </div>

        {/* Vector Search */}
        {showSearch && (
          <>
            <SearchBar
              onSearch={handleSearch}
              placeholder={isDoc ? "搜索文档内容..." : "输入问题，语义/关键字检索匹配的问答对..."}
            />
            {searchResults !== null && (
              <SearchResults
                items={searchResults}
                query={searchQueryText}
                loading={searchLoading}
              />
            )}
          </>
        )}

        {/* QA Form (modal) */}
        {editTarget && (
          <div className="modal-overlay" onClick={() => setEditTarget(null)}>
            <div className="modal-content modal-content-wide" onClick={(e) => e.stopPropagation()}>
              <QAPairForm
                initial={editTarget === "create" ? null : editTarget}
                onSave={handleSave}
                onCancel={() => setEditTarget(null)}
              />
            </div>
          </div>
        )}

        {/* Content list — hide when search results are shown */}
        {searchResults === null && (
          <>
            {isDoc ? (
              <DocumentList
                documents={documents}
                loading={docsLoading}
                onDelete={handleDeleteDoc}
                onReprocess={handleReprocess}
              />
            ) : (
              <>
                {qasLoading ? (
                  <p className="qa-loading">加载中...</p>
                ) : qaPairs.length === 0 ? (
                  <p className="home-empty">
                    {searchQuery ? "没有匹配的问答对" : "暂无问答对，点击上方按钮添加"}
                  </p>
                ) : (
                  <>
                    <div className="qa-list">
                      {qaPairs.map((qa) => (
                        <div key={qa.id} className="qa-item">
                          <div className="qa-item-body">
                            <div className="qa-item-q">
                              <span className="qa-label">Q</span>
                              <span>{searchQuery ? highlight(qa.question, searchQuery) : qa.question}</span>
                            </div>
                            <div className="qa-item-a">
                              <span className="qa-label qa-label-a">A</span>
                              <span>{searchQuery ? highlight(qa.answer, searchQuery) : qa.answer}</span>
                            </div>
                            {(qa.category || qa.tags) && (
                              <div className="qa-item-meta">
                                {qa.category && (
                                  <span className="qa-item-category">
                                    {qa.category}
                                  </span>
                                )}
                                {qa.tags && (
                                  <span className="qa-item-tags">{qa.tags}</span>
                                )}
                              </div>
                            )}
                          </div>
                          <div className="qa-item-actions">
                            <button
                              className="btn-icon"
                              title="编辑"
                              onClick={() => setEditTarget(qa)}
                            >
                              &#9998;
                            </button>
                            <button
                              className="btn-icon btn-danger"
                              title="删除"
                              onClick={() => handleDelete(qa)}
                            >
                              &#10005;
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>

                    {totalPages > 1 && (
                      <div className="pagination">
                        <button
                          disabled={page <= 1}
                          onClick={() => setPage(page - 1)}
                        >
                          上一页
                        </button>
                        <span>
                          {page} / {totalPages}
                        </span>
                        <button
                          disabled={page >= totalPages}
                          onClick={() => setPage(page + 1)}
                        >
                          下一页
                        </button>
                      </div>
                    )}
                  </>
                )}
              </>
            )}
          </>
        )}
      </div>

      {/* Batch Import Modal */}
      {showImport && (
        <BatchImport
          kbId={id!}
          onDone={() => {
            setShowImport(false);
            fetchKB();
            fetchQAs();
          }}
          onClose={() => setShowImport(false)}
        />
      )}
    </div>
  );
}
