import client from "./client";
import type { ApiResponse, PaginatedList } from "../types";
import type { Document, DocumentDetail } from "../types/document";

export async function listDocuments(
  kbId: string,
  params?: { skip?: number; limit?: number }
): Promise<PaginatedList<Document>> {
  const resp = await client.get<ApiResponse<PaginatedList<Document>>>(
    `/kb/${kbId}/documents`,
    { params }
  );
  return resp.data.data!;
}

export async function uploadDocument(
  kbId: string,
  file: File
): Promise<Document> {
  const form = new FormData();
  form.append("file", file);
  const resp = await client.post<ApiResponse<Document>>(
    `/kb/${kbId}/documents`,
    form,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
  return resp.data.data!;
}

export async function getDocument(
  kbId: string,
  docId: string
): Promise<DocumentDetail> {
  const resp = await client.get<ApiResponse<DocumentDetail>>(
    `/kb/${kbId}/documents/${docId}`
  );
  return resp.data.data!;
}

export async function deleteDocument(
  kbId: string,
  docId: string
): Promise<void> {
  await client.delete(`/kb/${kbId}/documents/${docId}`);
}

export async function reprocessDocument(
  kbId: string,
  docId: string
): Promise<Document> {
  const resp = await client.post<ApiResponse<Document>>(
    `/kb/${kbId}/documents/${docId}/reprocess`
  );
  return resp.data.data!;
}
