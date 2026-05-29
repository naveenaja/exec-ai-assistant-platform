"use client";

import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";

export function useRefreshIntelligence() {
  const queryClient = useQueryClient();

  async function refreshAll() {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: ["executive-summary"] }),
      queryClient.invalidateQueries({ queryKey: ["followups"] }),
      queryClient.invalidateQueries({ queryKey: ["opportunities"] }),
      queryClient.invalidateQueries({ queryKey: ["relationships"] }),
      queryClient.invalidateQueries({ queryKey: ["gmail-status"] }),
    ]);
    toast.success("Intelligence refreshed");
  }

  return { refreshAll };
}
