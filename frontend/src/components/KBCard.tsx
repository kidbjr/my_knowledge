import { type KnowledgeBase } from "../types";

interface Props {
  kb: KnowledgeBase;
  onEdit: (kb: KnowledgeBase) => void;
  onDelete: (kb: KnowledgeBase) => void;
  onClick: (kb: KnowledgeBase) => void;
}

export default function KBCard({ kb, onEdit, onDelete, onClick }: Props) {
  return (
    <div className="kb-card" onClick={() => onClick(kb)}>
      <div className="kb-card-icon">
        {kb.icon ? (
          <img src={kb.icon} alt={kb.name} />
        ) : (
          <div className="kb-card-icon-placeholder">
            {kb.name.charAt(0).toUpperCase()}
          </div>
        )}
      </div>
      <div className="kb-card-body">
        <h3 className="kb-card-name">{kb.name}</h3>
        <p className="kb-card-desc">{kb.description || "暂无描述"}</p>
        <div className="kb-card-meta">
          <span className="kb-card-type">{kb.kb_type === "qa" ? "问答型" : "文档型"}</span>
          <span className="kb-card-count">
            {kb.kb_type === "doc" ? `${kb.doc_count} 个文档` : `${kb.qa_count} 条问答`}
          </span>
        </div>
      </div>
      <div className="kb-card-actions" onClick={(e) => e.stopPropagation()}>
        <button
          className="btn-icon"
          title="编辑"
          onClick={() => onEdit(kb)}
        >
          &#9998;
        </button>
        <button
          className="btn-icon btn-danger"
          title="删除"
          onClick={() => onDelete(kb)}
        >
          &#10005;
        </button>
      </div>
    </div>
  );
}
