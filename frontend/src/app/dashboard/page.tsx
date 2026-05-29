"use client";

import { Suspense } from "react";
import {
  AlertTriangle,
  Briefcase,
  CheckSquare,
  Sparkles,
  Users,
} from "lucide-react";
import { ExecutiveBriefCard } from "@/components/cards/ExecutiveBriefCard";
import { ExecutiveSummaryCard } from "@/components/cards/ExecutiveSummaryCard";
import { FollowupCard } from "@/components/cards/FollowupCard";
import { OpportunityCard } from "@/components/cards/OpportunityCard";
import { RelationshipCard } from "@/components/cards/RelationshipCard";
import { RefreshIntelligenceButton } from "@/components/dashboard/RefreshIntelligenceButton";
import { GmailConnectedToast } from "@/components/onboarding/GmailConnectedToast";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { StatCard } from "@/components/ui/StatCard";
import { useExecutiveSummary } from "@/hooks/useExecutiveSummary";
import { useFollowups } from "@/hooks/useFollowups";
import { useOpportunities } from "@/hooks/useOpportunities";
import { useRelationships } from "@/hooks/useRelationships";
import { useGmailStatus } from "@/hooks/useGmailStatus";
import { GmailOnboardingCard } from "@/components/onboarding/GmailOnboardingCard";

function DashboardContent() {
  const gmailQuery = useGmailStatus();
  const summaryQuery = useExecutiveSummary();
  const followupsQuery = useFollowups(5);
  const opportunitiesQuery = useOpportunities(5);
  const relationshipsQuery = useRelationships(5);

  const isLoading =
    summaryQuery.isLoading ||
    followupsQuery.isLoading ||
    opportunitiesQuery.isLoading ||
    relationshipsQuery.isLoading;

  const hasError =
    summaryQuery.isError ||
    followupsQuery.isError ||
    opportunitiesQuery.isError ||
    relationshipsQuery.isError;

  const summary = summaryQuery.data?.executive_summary;
  const followups = followupsQuery.data?.follow_ups ?? [];
  const opportunities = opportunitiesQuery.data?.opportunities ?? [];
  const contacts = relationshipsQuery.data?.contacts ?? [];
  const importantContacts = contacts.filter((c) => c.importance_score >= 70).length;

  if (!gmailQuery.data?.connected) {
    return (
      <div className="p-6 lg:p-8">
        <GmailOnboardingCard />
      </div>
    );
  }

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <Suspense fallback={null}>
        <GmailConnectedToast />
      </Suspense>

      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Dashboard</h1>
          <p className="mt-1 text-sm text-slate-500">Your executive command center</p>
        </div>
        <RefreshIntelligenceButton />
      </div>

      {isLoading && <LoadingSpinner label="Loading executive intelligence..." />}

      {!isLoading && hasError && (
        <ErrorAlert message="Failed to load dashboard data. Try refreshing." />
      )}

      {!isLoading && !hasError && (
        <>
          {(summaryQuery.data?.message || followupsQuery.data?.message) && (
            <div className="mb-6 flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
              <p>{summaryQuery.data?.message || followupsQuery.data?.message}</p>
            </div>
          )}

          {summary?.executive_brief && (
            <div className="mb-8">
              <ExecutiveBriefCard brief={summary.executive_brief} />
            </div>
          )}

          <div className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard
              title="High Priority Emails"
              value={summary?.high_priority_emails ?? 0}
              icon={Briefcase}
              accent="red"
              subtitle="Requires immediate attention"
            />
            <StatCard
              title="Pending Tasks"
              value={summary?.pending_tasks.length ?? 0}
              icon={CheckSquare}
              accent="amber"
              subtitle="Extracted action items"
            />
            <StatCard
              title="Opportunities"
              value={opportunities.length}
              icon={Sparkles}
              accent="emerald"
              subtitle="Detected business opportunities"
            />
            <StatCard
              title="Important Contacts"
              value={importantContacts}
              icon={Users}
              accent="indigo"
              subtitle="Score 70+ relationships"
            />
          </div>

          {summary && (
            <div className="mb-8">
              <ExecutiveSummaryCard summary={summary} />
            </div>
          )}

          <div className="grid gap-6 lg:grid-cols-3">
            <div>
              <h2 className="mb-3 font-semibold text-slate-900">Recent Follow-ups</h2>
              <div className="space-y-3">
                {followups.slice(0, 3).map((item) => (
                  <FollowupCard key={`${item.subject}-${item.sender}`} followup={item} />
                ))}
              </div>
            </div>
            <div>
              <h2 className="mb-3 font-semibold text-slate-900">Top Opportunities</h2>
              <div className="space-y-3">
                {opportunities.slice(0, 3).map((item) => (
                  <OpportunityCard key={`${item.subject}-${item.sender}`} opportunity={item} />
                ))}
              </div>
            </div>
            <div>
              <h2 className="mb-3 font-semibold text-slate-900">Key Relationships</h2>
              <div className="space-y-3">
                {contacts.slice(0, 3).map((item) => (
                  <RelationshipCard key={item.email} contact={item} />
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

export default function DashboardPage() {
  return <DashboardContent />;
}
