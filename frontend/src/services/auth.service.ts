import api from "./api";
import type { ApiResponse, LoginRequest, LoginResponse } from "@/types/auth";

export async function login(credentials: LoginRequest): Promise<LoginResponse> {
  const { data } = await api.post<ApiResponse<LoginResponse>>("/auth/login", credentials);
  if (!data.success || !data.data) {
    throw new Error(data.message || "Login failed");
  }
  return data.data;
}
