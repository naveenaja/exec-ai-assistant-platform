"use client";

import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { login } from "@/services/auth.service";
import { fetchGmailStatus } from "@/services/gmail.service";
import { setAccessToken } from "@/lib/auth";
import type { LoginRequest } from "@/types/auth";

export function useLogin() {
  const router = useRouter();

  return useMutation({
    mutationFn: (credentials: LoginRequest) => login(credentials),
    onSuccess: async (data) => {
      setAccessToken(data.tokens.access_token);
      try {
        const status = await fetchGmailStatus();
        router.push(status.connected ? "/dashboard" : "/connect-gmail");
      } catch {
        router.push("/connect-gmail");
      }
    },
  });
}
