"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchFollowups } from "@/services/dashboard.service";

export function useFollowups(limit = 10) {
  return useQuery({
    queryKey: ["followups", limit],
    queryFn: () => fetchFollowups(limit),
    staleTime: 5 * 60 * 1000,
  });
}
