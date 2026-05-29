"use client";

import { ExecutiveBriefCard } from "@/components/cards/ExecutiveBriefCard";
import { ExecutiveSummaryCard } from "@/components/cards/ExecutiveSummaryCard";
import { RefreshIntelligenceButton } from "@/components/dashboard/RefreshIntelligenceButton";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { useExecutiveSummary } from "@/hooks/useExecutiveSummary";

export default function InboxIntelligencePage() {
  const summaryQuery = useExecutiveSummary();
  const summary = summaryQuery.data?.executive_summary;

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Inbox Intelligence</h1>
          <p className="mt-1 text-sm text-slate-500">AI analysis of your latest Gmail messages</p>
        </div>
        <RefreshIntelligenceButton />
      </div>

      {summaryQuery.isLoading && <LoadingSpinner />}
      {summaryQuery.isError && <ErrorAlert message="Failed to load inbox intelligence." />}
      {summary && (
        <div className="space-y-8">
          <ExecutiveBriefCard brief={summary.executive_brief} />
          <ExecutiveSummaryCard summary={summary} />
        </div>
      )}
    </div>
  );
}
