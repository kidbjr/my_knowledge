export interface Document {
  id: string;
  kb_id: string;
  title: string;
  file_name: string;
  file_type: string;
  file_size: number;
  status: string;
  chunk_count: number;
  created_at: string;
  updated_at: string;
}

export interface DocumentChunk {
  id: string;
  chunk_index: number;
  content: string;
  embedding_id?: string;
  token_count: number;
}

export interface DocumentDetail extends Document {
  chunks: DocumentChunk[];
}

export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export const STATUS_LABELS: Record<string, string> = {
  processing: "处理中",
  ready: "就绪",
  error: "失败",
};

export const FTYPE_LABELS: Record<string, string> = {
  pdf: "PDF",
  txt: "TXT",
  md: "Markdown",
  docx: "Word",
  html: "HTML",
};
