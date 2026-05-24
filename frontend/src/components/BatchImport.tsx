import { useState, useRef } from "react";
import { batchImportQAPairs } from "../api/qaPair";
import type { BatchImportResult } from "../types";

interface Props {
  kbId: string;
  onDone: () => void;
  onClose: () => void;
}

export default function BatchImport({ kbId, onDone, onClose }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<BatchImportResult | null>(null);
  const [error, setError] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  const handleImport = async () => {
    if (!file) return;
    setError("");
    setLoading(true);
    try {
      const res = await batchImportQAPairs(kbId, file);
      setResult(res);
      if (res.created > 0) onDone();
    } catch {
      setError("导入失败，请检查文件格式");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <h4>批量导入问答对</h4>
        <p className="modal-desc">
          支持 CSV 文件（UTF-8 / GBK 编码），表头需包含: <code>question, answer</code>，
          可选列: <code>tags, category</code>
        </p>

        {error && <div className="login-error">{error}</div>}

        <div className="batch-upload">
          <input
            ref={fileRef}
            type="file"
            accept=".csv"
            onChange={(e) => {
              setFile(e.target.files?.[0] || null);
              setResult(null);
            }}
          />
          {file && <p className="batch-file-name">已选择: {file.name}</p>}
        </div>

        {result && (
          <div className="batch-result">
            <p className="batch-success">成功导入 {result.created} 条</p>
            {result.errors.length > 0 && (
              <ul className="batch-errors">
                {result.errors.map((e, i) => (
                  <li key={i}>{e}</li>
                ))}
              </ul>
            )}
          </div>
        )}

        <div className="form-actions">
          <button type="button" className="btn-cancel" onClick={onClose}>
            关闭
          </button>
          <button
            type="button"
            className="btn-primary"
            onClick={handleImport}
            disabled={!file || loading}
          >
            {loading ? "导入中..." : "开始导入"}
          </button>
        </div>
      </div>
    </div>
  );
}
