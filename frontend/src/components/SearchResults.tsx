import type { SearchResultItem } from "../types";
import { highlight } from "../utils/highlight";

interface Props {
  items: SearchResultItem[];
  query: string;
  loading?: boolean;
  showKbName?: boolean;
}

function truncate(text: string, maxLen: number): string {
  if (text.length <= maxLen) return text;
  return text.slice(0, maxLen) + "...";
}

function itemKey(item: SearchResultItem): string {
  if (item.type === "document_chunk") {
    return `${item.document_id}-${item.chunk_index}`;
  }
  return item.qa_pair_id || "";
}

export default function SearchResults({ items, query, loading, showKbName }: Props) {
  if (loading) {
    return <p className="qa-loading">搜索中...</p>;
  }

  if (items.length === 0) {
    return <p className="home-empty">未找到匹配结果</p>;
  }

  const grouped: Record<string, SearchResultItem[]> = {};
  if (showKbName) {
    for (const item of items) {
      const name = item.kb_name || "未知知识库";
      if (!grouped[name]) grouped[name] = [];
      grouped[name].push(item);
    }
  }

  const renderItem = (item: SearchResultItem) => {
    const isDoc = item.type === "document_chunk";
    return (
      <div key={itemKey(item)} className="search-result-item">
        {isDoc ? (
          <>
            <div className="search-result-q">
              <span className="qa-label doc-label">DOC</span>
              <span>{highlight(item.title || "未命名文档", query)}</span>
              {item.chunk_index !== undefined && (
                <span className="chunk-badge">#{item.chunk_index + 1}</span>
              )}
            </div>
            <div className="search-result-a">
              <span>{highlight(truncate(item.content || "", 200), query)}</span>
            </div>
          </>
        ) : (
          <>
            <div className="search-result-q">
              <span className="qa-label">Q</span>
              <span>{highlight(item.question || "", query)}</span>
            </div>
            <div className="search-result-a">
              <span className="qa-label qa-label-a">A</span>
              <span>{highlight(truncate(item.answer || "", 200), query)}</span>
            </div>
          </>
        )}
        <div className="search-result-footer">
          {isDoc ? (
            <span className="search-result-meta">
              <span className="qa-item-category">文档块</span>
            </span>
          ) : (
            (item.category || item.tags) && (
              <span className="search-result-meta">
                {item.category && <span className="qa-item-category">{item.category}</span>}
                {item.tags && <span className="qa-item-tags">{item.tags}</span>}
              </span>
            )
          )}
          <span className="search-result-score">
            相关度: {(item.score * 100).toFixed(1)}%
          </span>
        </div>
      </div>
    );
  };

  if (showKbName && Object.keys(grouped).length > 0) {
    return (
      <div className="search-result-list">
        {Object.entries(grouped).map(([kbName, kbItems]) => (
          <div key={kbName} className="search-result-group">
            <div className="search-result-kb-header">{kbName}</div>
            {kbItems.map(renderItem)}
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="search-result-list">
      {items.map(renderItem)}
    </div>
  );
}
