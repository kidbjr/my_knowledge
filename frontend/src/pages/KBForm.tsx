import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { createKB, getKB, updateKB } from "../api/knowledgeBase";
import type { KnowledgeBaseCreate } from "../types";

interface Props {
  mode: "create" | "edit";
}

export default function KBForm({ mode }: Props) {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [icon, setIcon] = useState("");
  const [kbType, setKbType] = useState("qa");
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(mode === "edit");
  const [error, setError] = useState("");

  useEffect(() => {
    if (mode === "edit" && id) {
      getKB(id)
        .then((kb) => {
          setName(kb.name);
          setDescription(kb.description || "");
          setIcon(kb.icon || "");
        })
        .catch(() => setError("加载知识库信息失败"))
        .finally(() => setFetching(false));
    }
  }, [mode, id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const data: KnowledgeBaseCreate = {
        name: name.trim(),
        description: description.trim() || undefined,
        icon: icon.trim() || undefined,
        kb_type: kbType,
      };

      if (!data.name) {
        setError("名称不能为空");
        setLoading(false);
        return;
      }

      if (mode === "create") {
        await createKB(data);
      } else if (id) {
        await updateKB(id, data);
      }
      navigate("/");
    } catch {
      setError("操作失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  };

  if (fetching) {
    return (
      <div className="form-container">
        <p className="home-empty">加载中...</p>
      </div>
    );
  }

  return (
    <div className="form-container">
      <div className="form-header">
        <button className="btn-back" onClick={() => navigate(-1)}>
          &larr; 返回
        </button>
        <h2>{mode === "create" ? "新建知识库" : "编辑知识库"}</h2>
      </div>

      <form className="kb-form" onSubmit={handleSubmit}>
        {error && <div className="login-error">{error}</div>}

        <label htmlFor="name">名称 *</label>
        <input
          id="name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="知识库名称"
          required
        />

        <label htmlFor="description">描述</label>
        <textarea
          id="description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="简要描述知识库的内容"
          rows={3}
        />

        <label htmlFor="icon">图标 URL</label>
        <input
          id="icon"
          type="text"
          value={icon}
          onChange={(e) => setIcon(e.target.value)}
          placeholder="https://example.com/icon.png（可选）"
        />

        {mode === "create" && (
          <>
            <label>知识库类型</label>
            <div className="kb-type-selector">
              <label className={`kb-type-option ${kbType === "qa" ? "selected" : ""}`}>
                <input
                  type="radio"
                  name="kb_type"
                  value="qa"
                  checked={kbType === "qa"}
                  onChange={() => setKbType("qa")}
                />
                <div className="kb-type-card">
                  <span className="kb-type-icon">Q&A</span>
                  <span className="kb-type-name">问答型</span>
                  <span className="kb-type-desc">手动添加问答对，适合 FAQ</span>
                </div>
              </label>
              <label className={`kb-type-option ${kbType === "doc" ? "selected" : ""}`}>
                <input
                  type="radio"
                  name="kb_type"
                  value="doc"
                  checked={kbType === "doc"}
                  onChange={() => setKbType("doc")}
                />
                <div className="kb-type-card">
                  <span className="kb-type-icon">DOC</span>
                  <span className="kb-type-name">文档型</span>
                  <span className="kb-type-desc">上传文档自动解析，适合知识沉淀</span>
                </div>
              </label>
            </div>
          </>
        )}

        <div className="form-actions">
          <button
            type="button"
            className="btn-cancel"
            onClick={() => navigate("/")}
          >
            取消
          </button>
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "保存中..." : "保存"}
          </button>
        </div>
      </form>
    </div>
  );
}
