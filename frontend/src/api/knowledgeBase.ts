import client from "./client";
import type {
  ApiResponse,
  KnowledgeBase,
  KnowledgeBaseCreate,
  KnowledgeBaseUpdate,
  PaginatedList,
} from "../types";

export async function listKBs(params?: {
  skip?: number;
  limit?: number;
  search?: string;
}): Promise<PaginatedList<KnowledgeBase>> {
  const res = await client.get<ApiResponse<PaginatedList<KnowledgeBase>>>(
    "/knowledge-bases",
    { params }
  );
  return res.data.data;
}

export async function getKB(id: string): Promise<KnowledgeBase> {
  const res = await client.get<ApiResponse<KnowledgeBase>>(
    `/knowledge-bases/${id}`
  );
  return res.data.data;
}

export async function createKB(
  data: KnowledgeBaseCreate
): Promise<KnowledgeBase> {
  const res = await client.post<ApiResponse<KnowledgeBase>>(
    "/knowledge-bases",
    data
  );
  return res.data.data;
}

export async function updateKB(
  id: string,
  data: KnowledgeBaseUpdate
): Promise<KnowledgeBase> {
  const res = await client.put<ApiResponse<KnowledgeBase>>(
    `/knowledge-bases/${id}`,
    data
  );
  return res.data.data;
}

export async function deleteKB(id: string): Promise<void> {
  await client.delete(`/knowledge-bases/${id}`);
}

export async function reindexKB(id: string): Promise<{ indexed: number; errors: number; total: number }> {
  const res = await client.post<ApiResponse<{ indexed: number; errors: number; total: number }>>(
    `/knowledge-bases/${id}/reindex`
  );
  return res.data.data;
}
