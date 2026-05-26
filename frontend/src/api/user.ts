import client from "./client";
import type { ApiResponse, User } from "../types";

export async function getMe(): Promise<User> {
  const res = await client.get<ApiResponse<User>>("/users/me");
  return res.data.data;
}

export async function updateMe(data: { display_name: string }): Promise<User> {
  const res = await client.put<ApiResponse<User>>("/users/me", data);
  return res.data.data;
}

export async function changePassword(data: {
  old_password: string;
  new_password: string;
}): Promise<void> {
  await client.put("/users/me/password", data);
}
