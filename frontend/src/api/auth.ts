import client from "./client";
import type { LoginRequest, RegisterRequest, LoginResponse, ApiResponse } from "../types";

export async function login(data: LoginRequest): Promise<LoginResponse> {
  const res = await client.post<ApiResponse<LoginResponse>>("/auth/login", data);
  return res.data.data;
}

export async function register(data: RegisterRequest): Promise<LoginResponse> {
  const res = await client.post<ApiResponse<LoginResponse>>("/auth/register", data);
  return res.data.data;
}

export async function setupPassword(password: string): Promise<void> {
  await client.post("/auth/setup-password", { password });
}
