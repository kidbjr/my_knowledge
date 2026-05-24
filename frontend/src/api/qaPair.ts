import client from "./client";
import type {
  ApiResponse,
  QAPair,
  QAPairCreate,
  QAPairUpdate,
  BatchImportResult,
  PaginatedList,
} from "../types";

export async function listQAPairs(
  kbId: string,
  params?: { skip?: number; limit?: number; search?: string; category?: string }
): Promise<PaginatedList<QAPair>> {
  const res = await client.get<ApiResponse<PaginatedList<QAPair>>>(
    `/kb/${kbId}/qa-pairs`,
    { params }
  );
  return res.data.data;
}

export async function createQAPair(
  kbId: string,
  data: QAPairCreate
): Promise<QAPair> {
  const res = await client.post<ApiResponse<QAPair>>(
    `/kb/${kbId}/qa-pairs`,
    data
  );
  return res.data.data;
}

export async function updateQAPair(
  kbId: string,
  qaId: string,
  data: QAPairUpdate
): Promise<QAPair> {
  const res = await client.put<ApiResponse<QAPair>>(
    `/kb/${kbId}/qa-pairs/${qaId}`,
    data
  );
  return res.data.data;
}

export async function deleteQAPair(
  kbId: string,
  qaId: string
): Promise<void> {
  await client.delete(`/kb/${kbId}/qa-pairs/${qaId}`);
}

export async function batchImportQAPairs(
  kbId: string,
  file: File
): Promise<BatchImportResult> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await client.post<ApiResponse<BatchImportResult>>(
    `/kb/${kbId}/qa-pairs/batch`,
    formData,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return res.data.data;
}
