"use client";

import { useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { isAuthenticated } from "@/lib/auth";
import { useGmailStatus } from "@/hooks/useGmailStatus";
import { Sidebar } from "./Sidebar";
import { DashboardHeader } from "./DashboardHeader";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";

export function DashboardShell({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [authReady, setAuthReady] = useState(false);
  const gmailQuery = useGmailStatus();

  const isSettings = pathname === "/dashboard/settings";

  useEffect(() => {
    if (!isAuthenticated()) {
      router.replace("/login");
      return;
    }
    setAuthReady(true);
  }, [router]);

  useEffect(() => {
    if (!authReady || gmailQuery.isLoading) return;
    if (!gmailQuery.data?.connected && !isSettings) {
      router.replace("/connect-gmail");
    }
  }, [authReady, gmailQuery.isLoading, gmailQuery.data?.connected, isSettings, router]);

  if (!authReady || gmailQuery.isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50">
        <LoadingSpinner label="Loading workspace..." />
      </div>
    );
  }

  if (!gmailQuery.data?.connected && !isSettings) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50">
        <LoadingSpinner label="Redirecting to Gmail setup..." />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <DashboardHeader />
        <main className="flex-1 overflow-y-auto">{children}</main>
      </div>
    </div>
  );
}
