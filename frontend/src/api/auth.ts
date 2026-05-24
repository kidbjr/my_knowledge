import client from "./client";
import type { LoginRequest, TokenResponse, ApiResponse } from "../types";

export async function login(data: LoginRequest): Promise<TokenResponse> {
  const res = await client.post<ApiResponse<TokenResponse>>("/auth/login", data);
  return res.data.data;
}
