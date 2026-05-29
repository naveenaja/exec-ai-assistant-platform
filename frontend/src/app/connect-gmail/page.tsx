"use client";

import Link from "next/link";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { ConnectGmailContent } from "@/components/onboarding/ConnectGmailContent";

export default function ConnectGmailPage() {
  return (
    <AuthGuard>
      <ConnectGmailContent />
      <p className="pb-8 text-center text-sm text-slate-500">
        <Link href="/dashboard/settings" className="text-indigo-600 hover:underline">
          Go to Settings
        </Link>
      </p>
    </AuthGuard>
  );
}
