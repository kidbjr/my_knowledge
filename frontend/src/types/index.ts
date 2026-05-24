export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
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
  qa_pair_id: string;
  kb_id?: string;
  kb_name?: string;
  question: string;
  answer: string;
  tags: string | null;
  category: string | null;
  score: number;
}

export interface SearchRequest {
  query: string;
  mode?: "semantic" | "keyword" | "hybrid";
  top_k?: number;
  kb_ids?: string[];
}
