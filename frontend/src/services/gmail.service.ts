import api from "./api";
import type { GoogleConnectionStatus, GoogleLoginResponse } from "@/types/gmail";

export async function fetchGmailStatus(): Promise<GoogleConnectionStatus> {
  const { data } = await api.get<GoogleConnectionStatus>("/google/status");
  return data;
}

export async function fetchGmailLoginUrl(): Promise<GoogleLoginResponse> {
  const { data } = await api.get<GoogleLoginResponse>("/google/login");
  return data;
}

export async function disconnectGmail(): Promise<void> {
  await api.delete("/google/disconnect");
}

export async function startGmailOAuth(): Promise<void> {
  const { authorization_url } = await fetchGmailLoginUrl();
  window.location.href = authorization_url;
}
