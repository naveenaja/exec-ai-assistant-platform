"use client";

import { FollowupCard } from "@/components/cards/FollowupCard";
import { RefreshIntelligenceButton } from "@/components/dashboard/RefreshIntelligenceButton";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { useFollowups } from "@/hooks/useFollowups";

export default function FollowUpsPage() {
  const followupsQuery = useFollowups();
  const followups = followupsQuery.data?.follow_ups ?? [];

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Follow-ups</h1>
          <p className="mt-1 text-sm text-slate-500">Emails requiring your response</p>
        </div>
        <RefreshIntelligenceButton />
      </div>

      {followupsQuery.isLoading && <LoadingSpinner />}
      {followupsQuery.isError && <ErrorAlert message="Failed to load follow-ups." />}
      {!followupsQuery.isLoading && followups.length === 0 && (
        <p className="rounded-xl border border-dashed p-8 text-center text-slate-500">
          No follow-ups detected
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        {followups.map((item) => (
          <FollowupCard key={`${item.subject}-${item.sender}`} followup={item} />
        ))}
      </div>
    </div>
  );
}
