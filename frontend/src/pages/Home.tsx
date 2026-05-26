import { useEffect, useState, useCallback, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../stores/auth";
import { listKBs, deleteKB } from "../api/knowledgeBase";
import { searchGlobal } from "../api/search";
import type { KnowledgeBase, SearchResultItem } from "../types";
import KBCard from "../components/KBCard";
import SearchBar from "../components/SearchBar";
import SearchResults from "../components/SearchResults";

export default function Home() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [kbs, setKbs] = useState<KnowledgeBase[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const pageSize = 12;

  // 向量检索
  const [searchResults, setSearchResults] = useState<SearchResultItem[] | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchQueryText, setSearchQueryText] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  const fetchKBs = useCallback(async (searchTerm?: string, p?: number) => {
    setLoading(true);
    const currentPage = p ?? page;
    try {
      const data = await listKBs({
        search: searchTerm || undefined,
        skip: (currentPage - 1) * pageSize,
        limit: pageSize,
      });
      setKbs(data.items);
      setTotal(data.total);
    } finally {
      setLoading(false);
    }
  }, [page]);

  useEffect(() => {
    fetchKBs();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  // Close menu on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setSearch(searchInput);
    setPage(1);
    fetchKBs(searchInput, 1);
  };

  const handleDelete = async (kb: KnowledgeBase) => {
    if (!confirm(`确定要删除知识库"${kb.name}"吗？此操作不可撤销。`)) return;
    await deleteKB(kb.id);
    fetchKBs(search);
  };

  const handleVectorSearch = async (query: string, mode: "semantic" | "keyword" | "hybrid") => {
    setSearchQueryText(query);
    setSearchLoading(true);
    setSearchResults(null);
    try {
      const res = await searchGlobal(query, undefined, mode);
      setSearchResults(res.items);
    } catch {
      setSearchResults([]);
    } finally {
      setSearchLoading(false);
    }
  };

  return (
    <div className="home-container">
      <header className="home-header">
        <h1>MyKnowledge</h1>
        <div className="home-header-right">
          <button
            className="btn-primary"
            onClick={() => navigate("/kb/create")}
          >
            + 新建知识库
          </button>
          <div className="user-menu" ref={menuRef}>
            <button
              className="user-menu-trigger"
              onClick={() => setMenuOpen(!menuOpen)}
            >
              <span className="user-avatar-sm">
                {user?.display_name?.charAt(0).toUpperCase() || "U"}
              </span>
              {user?.display_name || "用户"}
            </button>
            {menuOpen && (
              <div className="user-menu-dropdown">
                <button onClick={() => { navigate("/profile"); setMenuOpen(false); }}>
                  个人中心
                </button>
                {user?.role === "admin" && (
                  <button onClick={() => { navigate("/admin"); setMenuOpen(false); }}>
                    系统设置
                  </button>
                )}
                <hr />
                <button onClick={() => { logout(); navigate("/login"); }}>
                  退出登录
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <div className="home-toolbar">
        <SearchBar
          onSearch={handleVectorSearch}
          placeholder="输入问题，跨知识库检索..."
          loading={searchLoading}
        />
      </div>

      <main className="home-main">
        {searchResults !== null ? (
          <>
            <div className="home-toolbar" style={{ paddingBottom: 0 }}>
              <button
                className="btn-back"
                onClick={() => {
                  setSearchResults(null);
                  setSearchQueryText("");
                }}
              >
                &larr; 返回知识库列表
              </button>
            </div>
            <SearchResults
              items={searchResults}
              query={searchQueryText}
              loading={searchLoading}
              showKbName
            />
          </>
        ) : (
          <>
            <form className="search-bar" onSubmit={handleSearch} style={{ marginBottom: 20 }}>
              <input
                type="text"
                placeholder="搜索知识库..."
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
              />
              <button type="submit">搜索</button>
            </form>

            {loading ? (
              <p className="home-empty">加载中...</p>
            ) : kbs.length === 0 ? (
              <div className="home-empty">
                <p>暂无知识库</p>
                <button
                  className="btn-primary"
                  onClick={() => navigate("/kb/create")}
                >
                  创建第一个知识库
                </button>
              </div>
            ) : (
              <>
                <div className="kb-grid">
                  {kbs.map((kb) => (
                    <KBCard
                      key={kb.id}
                      kb={kb}
                      onClick={(kb) => navigate(`/kb/${kb.id}`)}
                      onEdit={(kb) => navigate(`/kb/${kb.id}/edit`)}
                      onDelete={handleDelete}
                    />
                  ))}
                </div>

                {total > pageSize && (
                  <div className="pagination">
                    <button
                      disabled={page <= 1}
                      onClick={() => setPage(page - 1)}
                    >
                      上一页
                    </button>
                    <span>{page} / {Math.ceil(total / pageSize)}</span>
                    <button
                      disabled={page >= Math.ceil(total / pageSize)}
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
      </main>
    </div>
  );
}
