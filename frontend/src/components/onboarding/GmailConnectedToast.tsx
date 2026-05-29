"use client";

import { useEffect } from "react";
import { useSearchParams } from "next/navigation";
import toast from "react-hot-toast";
import { useQueryClient } from "@tanstack/react-query";

export function GmailConnectedToast() {
  const searchParams = useSearchParams();
  const queryClient = useQueryClient();

  useEffect(() => {
    if (searchParams.get("gmail") === "connected") {
      toast.success("Gmail Connected Successfully");
      queryClient.invalidateQueries({ queryKey: ["gmail-status"] });
      window.history.replaceState({}, "", "/dashboard");
    }
  }, [searchParams, queryClient]);

  return null;
}
