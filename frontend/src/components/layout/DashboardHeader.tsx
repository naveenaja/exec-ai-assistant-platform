"use client";

import { useConnectGmail } from "@/hooks/useConnectGmail";
import { useGmailStatus } from "@/hooks/useGmailStatus";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Mail, RefreshCw } from "lucide-react";

export function DashboardHeader() {
  const { data: gmailStatus } = useGmailStatus();
  const connectMutation = useConnectGmail();

  return (
    <header className="sticky top-0 z-10 flex flex-col gap-4 border-b border-slate-200 bg-white/95 px-4 py-4 backdrop-blur sm:flex-row sm:items-center sm:justify-between lg:px-8">
      <div>
        <h2 className="text-sm font-medium text-slate-500">Executive AI Assistant</h2>
        <p className="text-lg font-semibold text-slate-900">Intelligence Dashboard</p>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        {gmailStatus?.connected ? (
          <>
            <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
              <Mail className="h-4 w-4 text-indigo-600" />
              <div className="text-left">
                <p className="text-xs text-slate-500">Connected Gmail</p>
                <p className="text-sm font-medium text-slate-900">
                  {gmailStatus.google_email}
                </p>
              </div>
            </div>
            <Badge variant="success">Connected</Badge>
            <Button
              variant="outline"
              size="sm"
              onClick={() => connectMutation.mutate()}
              disabled={connectMutation.isPending}
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Reconnect Gmail
            </Button>
          </>
        ) : (
          <Badge variant="warning">Not Connected</Badge>
        )}
      </div>
    </header>
  );
}
