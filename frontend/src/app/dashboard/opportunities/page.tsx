"use client";

import { OpportunityCard } from "@/components/cards/OpportunityCard";
import { RefreshIntelligenceButton } from "@/components/dashboard/RefreshIntelligenceButton";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { useOpportunities } from "@/hooks/useOpportunities";

export default function OpportunitiesPage() {
  const opportunitiesQuery = useOpportunities();
  const opportunities = opportunitiesQuery.data?.opportunities ?? [];

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Opportunities</h1>
          <p className="mt-1 text-sm text-slate-500">AI-detected business opportunities</p>
        </div>
        <RefreshIntelligenceButton />
      </div>

      {opportunitiesQuery.isLoading && <LoadingSpinner />}
      {opportunitiesQuery.isError && <ErrorAlert message="Failed to load opportunities." />}
      {!opportunitiesQuery.isLoading && opportunities.length === 0 && (
        <p className="rounded-xl border border-dashed p-8 text-center text-slate-500">
          No opportunities detected
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        {opportunities.map((item) => (
          <OpportunityCard key={`${item.subject}-${item.sender}`} opportunity={item} />
        ))}
      </div>
    </div>
  );
}
