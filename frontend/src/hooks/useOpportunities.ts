"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchOpportunities } from "@/services/dashboard.service";

export function useOpportunities(limit = 10) {
  return useQuery({
    queryKey: ["opportunities", limit],
    queryFn: () => fetchOpportunities(limit),
    staleTime: 5 * 60 * 1000,
  });
}
