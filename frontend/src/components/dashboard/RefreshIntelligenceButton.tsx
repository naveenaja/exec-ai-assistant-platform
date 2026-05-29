"use client";

import { RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useRefreshIntelligence } from "@/hooks/useRefreshIntelligence";
import { useExecutiveSummary } from "@/hooks/useExecutiveSummary";
import { useFollowups } from "@/hooks/useFollowups";
import { useOpportunities } from "@/hooks/useOpportunities";
import { useRelationships } from "@/hooks/useRelationships";

export function RefreshIntelligenceButton() {
  const { refreshAll } = useRefreshIntelligence();
  const summaryQuery = useExecutiveSummary();
  const followupsQuery = useFollowups();
  const opportunitiesQuery = useOpportunities();
  const relationshipsQuery = useRelationships();

  const isLoading =
    summaryQuery.isFetching ||
    followupsQuery.isFetching ||
    opportunitiesQuery.isFetching ||
    relationshipsQuery.isFetching;

  return (
    <Button onClick={refreshAll} disabled={isLoading} size="sm">
      <RefreshCw className={`h-4 w-4 ${isLoading ? "animate-spin" : ""}`} />
      Refresh Intelligence
    </Button>
  );
}
