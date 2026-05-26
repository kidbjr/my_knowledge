import { useRef, useState } from "react";

interface Props {
  onUpload: (file: File) => Promise<void>;
  uploading: boolean;
  accept?: string;
}

export default function DocumentUpload({ onUpload, uploading, accept }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState("");

  const allowed = accept || ".pdf,.txt,.md,.docx,.html";

  function handleFile(file: File) {
    setError("");
    const ext = "." + file.name.split(".").pop()?.toLowerCase();
    if (!allowed.split(",").includes(ext)) {
      setError(`不支持的文件类型: ${ext}，支持: ${allowed}`);
      return;
    }
    onUpload(file).catch((e) => setError(e?.message || "上传失败"));
  }

  return (
    <div className="document-upload">
      <div
        className={`upload-zone ${dragOver ? "drag-over" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          const file = e.dataTransfer.files[0];
          if (file) handleFile(file);
        }}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept={allowed}
          style={{ display: "none" }}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFile(file);
            e.target.value = "";
          }}
        />
        {uploading ? (
          <span>上传中...</span>
        ) : (
          <>
            <span className="upload-icon">+</span>
            <p>点击或拖拽文件到此处上传</p>
            <p className="upload-hint">支持 PDF、TXT、Markdown、Word、HTML</p>
          </>
        )}
      </div>
      {error && <p className="upload-error">{error}</p>}
    </div>
  );
}
