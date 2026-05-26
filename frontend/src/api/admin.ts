import client from "./client";
import type { ApiResponse, User, PaginatedList } from "../types";

export async function listUsers(params?: {
  skip?: number;
  limit?: number;
}): Promise<PaginatedList<User>> {
  const res = await client.get<ApiResponse<PaginatedList<User>>>("/admin/users", { params });
  return res.data.data;
}

export async function inviteUser(email: string): Promise<User> {
  const res = await client.post<ApiResponse<User>>("/admin/invitations", { email });
  return res.data.data;
}

export async function listInvitedUsers(params?: {
  skip?: number;
  limit?: number;
}): Promise<PaginatedList<User>> {
  const res = await client.get<ApiResponse<PaginatedList<User>>>("/admin/invitations", { params });
  return res.data.data;
}

export async function cancelInvitation(userId: string): Promise<void> {
  await client.delete(`/admin/invitations/${userId}`);
}
