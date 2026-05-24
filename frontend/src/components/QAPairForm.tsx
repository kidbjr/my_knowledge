import { useState, useEffect } from "react";
import type { QAPair, QAPairCreate } from "../types";

interface Props {
  initial?: QAPair | null;
  onSave: (data: QAPairCreate, id?: string) => Promise<void>;
  onCancel: () => void;
}

export default function QAPairForm({ initial, onSave, onCancel }: Props) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [tags, setTags] = useState("");
  const [category, setCategory] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const isEdit = !!initial;

  useEffect(() => {
    if (initial) {
      setQuestion(initial.question);
      setAnswer(initial.answer);
      setTags(initial.tags || "");
      setCategory(initial.category || "");
    }
  }, [initial]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    const q = question.trim();
    const a = answer.trim();
    if (!q || !a) {
      setError("问题和答案不能为空");
      return;
    }

    setLoading(true);
    try {
      const data: QAPairCreate = {
        question: q,
        answer: a,
        tags: tags.trim() || undefined,
        category: category.trim() || undefined,
      };
      await onSave(data, initial?.id);
    } catch {
      setError("保存失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="qa-form" onSubmit={handleSubmit}>
      <h4>{isEdit ? "编辑问答对" : "新增问答对"}</h4>

      {error && <div className="login-error">{error}</div>}

      <label htmlFor="qa-question">问题 *</label>
      <textarea
        id="qa-question"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="输入问题"
        rows={2}
        required
      />

      <label htmlFor="qa-answer">答案 *</label>
      <textarea
        id="qa-answer"
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        placeholder="输入答案"
        rows={3}
        required
      />

      <div className="qa-form-row">
        <div className="qa-form-field">
          <label htmlFor="qa-category">分类</label>
          <input
            id="qa-category"
            type="text"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder="可选"
          />
        </div>
        <div className="qa-form-field">
          <label htmlFor="qa-tags">标签</label>
          <input
            id="qa-tags"
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            placeholder="逗号分隔，可选"
          />
        </div>
      </div>

      <div className="form-actions">
        <button type="button" className="btn-cancel" onClick={onCancel}>
          取消
        </button>
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? "保存中..." : "保存"}
        </button>
      </div>
    </form>
  );
}
