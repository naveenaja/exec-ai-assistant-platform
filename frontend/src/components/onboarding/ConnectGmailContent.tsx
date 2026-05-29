"use client";

import { useConnectGmail } from "@/hooks/useConnectGmail";
import {
  Bell,
  Loader2,
  Mail,
  RefreshCw,
  Sparkles,
  Target,
  Users,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const features = [
  { icon: Sparkles, label: "Executive Summary" },
  { icon: Mail, label: "AI Reply Generation" },
  { icon: Bell, label: "Follow-up Detection" },
  { icon: Target, label: "Opportunity Intelligence" },
  { icon: Users, label: "Relationship Tracking" },
];

export function ConnectGmailContent() {
  const connectMutation = useConnectGmail();

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-slate-50 to-indigo-50 px-4 py-12">
      <Card className="w-full max-w-lg shadow-lg">
        <CardHeader className="text-center">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-indigo-600">
            <Mail className="h-8 w-8 text-white" />
          </div>
          <CardTitle className="text-2xl">Connect Your Gmail Account</CardTitle>
          <CardDescription className="text-base">
            Connect Gmail to enable AI-powered executive intelligence across your inbox.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <ul className="space-y-3">
            {features.map(({ icon: Icon, label }) => (
              <li
                key={label}
                className="flex items-center gap-3 rounded-lg bg-slate-50 px-4 py-3 text-sm text-slate-700"
              >
                <Icon className="h-4 w-4 shrink-0 text-indigo-600" />
                {label}
              </li>
            ))}
          </ul>

          <Button
            className="w-full"
            size="lg"
            onClick={() => connectMutation.mutate()}
            disabled={connectMutation.isPending}
          >
            {connectMutation.isPending ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Connecting...
              </>
            ) : (
              <>
                <RefreshCw className="h-4 w-4" />
                Connect Gmail
              </>
            )}
          </Button>

          <p className="text-center text-xs text-slate-500">
            You will be redirected to Google to authorize read-only Gmail access.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
