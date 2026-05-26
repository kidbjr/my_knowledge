export interface User {
  id: string;
  email: string;
  display_name: string;
  role: string;
  status: string;
  has_password: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  display_name: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface ApiResponse<T = unknown> {
  code: number;
  data: T;
  message: string;
}

export interface KnowledgeBase {
  id: string;
  name: string;
  description: string | null;
  icon: string | null;
  kb_type: string;
  status: string;
  created_at: string;
  updated_at: string;
  qa_count: number;
  doc_count: number;
}

export interface KnowledgeBaseCreate {
  name: string;
  description?: string;
  icon?: string;
  kb_type?: string;
}

export interface KnowledgeBaseUpdate {
  name?: string;
  description?: string;
  icon?: string;
  status?: string;
}

export interface PaginatedList<T> {
  items: T[];
  total: number;
}

export interface QAPair {
  id: string;
  kb_id: string;
  question: string;
  answer: string;
  tags: string | null;
  category: string | null;
  embedding_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface QAPairCreate {
  question: string;
  answer: string;
  tags?: string;
  category?: string;
}

export interface QAPairUpdate {
  question?: string;
  answer?: string;
  tags?: string;
  category?: string;
}

export interface BatchImportResult {
  created: number;
  errors: string[];
}

export interface SearchResultItem {
  type?: string; // "qa" | "document_chunk"
  kb_id?: string;
  kb_name?: string;
  score: number;
  match_type?: string;

  // QA fields
  qa_pair_id?: string;
  question?: string;
  answer?: string;
  tags?: string | null;
  category?: string | null;

  // Document chunk fields
  document_id?: string;
  title?: string;
  chunk_index?: number;
  content?: string;
}

export interface SearchRequest {
  query: string;
  mode?: "semantic" | "keyword" | "hybrid";
  top_k?: number;
  kb_ids?: string[];
}
