import type { Document } from "../types/document";
import { formatFileSize, STATUS_LABELS, FTYPE_LABELS } from "../types/document";

interface Props {
  documents: Document[];
  loading: boolean;
  onDelete: (doc: Document) => void;
  onReprocess: (doc: Document) => void;
}

export default function DocumentList({ documents, loading, onDelete, onReprocess }: Props) {
  if (loading) {
    return <div className="loading">加载中...</div>;
  }

  if (documents.length === 0) {
    return <div className="empty-state">暂无文档，请上传</div>;
  }

  return (
    <div className="document-list">
      <table className="doc-table">
        <thead>
          <tr>
            <th>文件名</th>
            <th>类型</th>
            <th>大小</th>
            <th>分块数</th>
            <th>状态</th>
            <th>上传时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          {documents.map((doc) => (
            <tr key={doc.id} className={doc.status === "error" ? "row-error" : ""}>
              <td className="doc-name" title={doc.file_name}>{doc.title}</td>
              <td><span className="badge">{FTYPE_LABELS[doc.file_type] || doc.file_type}</span></td>
              <td>{formatFileSize(doc.file_size)}</td>
              <td>{doc.chunk_count}</td>
              <td>
                <span className={`status-tag status-${doc.status}`}>
                  {STATUS_LABELS[doc.status] || doc.status}
                </span>
              </td>
              <td>{new Date(doc.created_at).toLocaleDateString("zh-CN")}</td>
              <td className="actions">
                <button
                  className="btn-sm"
                  onClick={() => onReprocess(doc)}
                  title="重新处理"
                >
                  &#x21bb;
                </button>
                <button
                  className="btn-sm btn-danger"
                  onClick={() => onDelete(doc)}
                  title="删除"
                >
                  &times;
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
