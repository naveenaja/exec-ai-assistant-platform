"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { disconnectGmail, startGmailOAuth } from "@/services/gmail.service";

export function useConnectGmail() {
  return useMutation({
    mutationFn: startGmailOAuth,
  });
}

export function useDisconnectGmail() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: disconnectGmail,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["gmail-status"] });
    },
  });
}
