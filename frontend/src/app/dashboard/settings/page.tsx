"use client";

import { useRouter } from "next/navigation";
import toast from "react-hot-toast";
import { Mail, Trash2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { useConnectGmail, useDisconnectGmail } from "@/hooks/useConnectGmail";
import { useGmailStatus } from "@/hooks/useGmailStatus";

function formatDate(value: string | null): string {
  if (!value) return "—";
  return new Date(value).toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export default function SettingsPage() {
  const router = useRouter();
  const gmailQuery = useGmailStatus();
  const connectMutation = useConnectGmail();
  const disconnectMutation = useDisconnectGmail();

  async function handleDisconnect() {
    await disconnectMutation.mutateAsync();
    toast.success("Gmail disconnected");
    router.push("/connect-gmail");
  }

  if (gmailQuery.isLoading) {
    return (
      <div className="p-8">
        <LoadingSpinner label="Loading settings..." />
      </div>
    );
  }

  const status = gmailQuery.data;

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900">Settings</h1>
        <p className="mt-1 text-sm text-slate-500">Manage your Gmail integration</p>
      </div>

      <Card className="max-w-2xl">
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-indigo-100 p-2">
              <Mail className="h-5 w-5 text-indigo-600" />
            </div>
            <div>
              <CardTitle>Gmail Connection</CardTitle>
              <CardDescription>OAuth integration for inbox intelligence</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-lg bg-slate-50 p-4">
              <p className="text-xs font-medium uppercase text-slate-500">Status</p>
              <div className="mt-2">
                {status?.connected ? (
                  <Badge variant="success">Connected</Badge>
                ) : (
                  <Badge variant="warning">Not Connected</Badge>
                )}
              </div>
            </div>
            <div className="rounded-lg bg-slate-50 p-4">
              <p className="text-xs font-medium uppercase text-slate-500">Connected Gmail</p>
              <p className="mt-2 text-sm font-medium text-slate-900">
                {status?.google_email ?? "—"}
              </p>
            </div>
            <div className="rounded-lg bg-slate-50 p-4 sm:col-span-2">
              <p className="text-xs font-medium uppercase text-slate-500">Connection Date</p>
              <p className="mt-2 text-sm font-medium text-slate-900">
                {formatDate(status?.connected_at ?? null)}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-3">
            {!status?.connected ? (
              <Button onClick={() => connectMutation.mutate()} disabled={connectMutation.isPending}>
                Connect Gmail
              </Button>
            ) : (
              <>
                <Button
                  variant="outline"
                  onClick={() => connectMutation.mutate()}
                  disabled={connectMutation.isPending}
                >
                  Reconnect Gmail
                </Button>
                <Button
                  variant="destructive"
                  onClick={handleDisconnect}
                  disabled={disconnectMutation.isPending}
                >
                  <Trash2 className="h-4 w-4" />
                  Disconnect Gmail
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
