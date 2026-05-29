"use client";

import { RelationshipCard } from "@/components/cards/RelationshipCard";
import { RefreshIntelligenceButton } from "@/components/dashboard/RefreshIntelligenceButton";
import { ErrorAlert } from "@/components/ui/ErrorAlert";
import { LoadingSpinner } from "@/components/ui/LoadingSpinner";
import { useRelationships } from "@/hooks/useRelationships";

export default function RelationshipsPage() {
  const relationshipsQuery = useRelationships();
  const contacts = relationshipsQuery.data?.contacts ?? [];

  return (
    <div className="p-4 pt-16 lg:p-8 lg:pt-8">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Relationships</h1>
          <p className="mt-1 text-sm text-slate-500">Contact intelligence and importance scores</p>
        </div>
        <RefreshIntelligenceButton />
      </div>

      {relationshipsQuery.isLoading && <LoadingSpinner />}
      {relationshipsQuery.isError && <ErrorAlert message="Failed to load relationships." />}
      {!relationshipsQuery.isLoading && contacts.length === 0 && (
        <p className="rounded-xl border border-dashed p-8 text-center text-slate-500">
          No contacts analyzed
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        {contacts.map((item) => (
          <RelationshipCard key={item.email} contact={item} />
        ))}
      </div>
    </div>
  );
}
