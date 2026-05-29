"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchGmailStatus } from "@/services/gmail.service";

export function useGmailStatus() {
  return useQuery({
    queryKey: ["gmail-status"],
    queryFn: fetchGmailStatus,
    staleTime: 60 * 1000,
    retry: 1,
  });
}
