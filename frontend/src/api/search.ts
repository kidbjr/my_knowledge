import client from "./client";
import type { ApiResponse, SearchResultItem, SearchRequest } from "../types";

export async function searchKB(
  kbId: string,
  query: string,
  mode: "semantic" | "keyword" | "hybrid" = "hybrid",
  topK: number = 10
): Promise<{ items: SearchResultItem[]; total: number }> {
  const res = await client.post<ApiResponse<{ items: SearchResultItem[]; total: number }>>(
    `/kb/${kbId}/search`,
    { query, mode, top_k: topK } satisfies SearchRequest
  );
  return res.data.data;
}

export async function searchGlobal(
  query: string,
  kbIds?: string[],
  mode: "semantic" | "keyword" | "hybrid" = "hybrid",
  topK: number = 10
): Promise<{ items: SearchResultItem[]; total: number }> {
  const res = await client.post<ApiResponse<{ items: SearchResultItem[]; total: number }>>(
    "/search",
    { query, mode, top_k: topK, kb_ids: kbIds } satisfies SearchRequest
  );
  return res.data.data;
}
