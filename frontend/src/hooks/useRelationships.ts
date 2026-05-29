"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchRelationships } from "@/services/dashboard.service";

export function useRelationships(limit = 20) {
  return useQuery({
    queryKey: ["relationships", limit],
    queryFn: () => fetchRelationships(limit),
    staleTime: 5 * 60 * 1000,
  });
}
