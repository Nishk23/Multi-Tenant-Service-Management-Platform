"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { MetricCard } from "@/components/MetricCard";
import { PageHeader } from "@/components/PageHeader";
import { apiFetch, DashboardSummary } from "@/lib/api";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);

  useEffect(() => {
    apiFetch<DashboardSummary>("/dashboard/summary").then(setSummary);
  }, []);

  return (
    <AppShell>
      <PageHeader title="Dashboard" subtitle="Tenant-scoped service and incident metrics." />
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <MetricCard label="Total services" value={summary?.total_services ?? 0} />
        <MetricCard label="Open incidents" value={summary?.open_incidents ?? 0} />
        <MetricCard label="Resolved incidents" value={summary?.resolved_incidents ?? 0} />
        <MetricCard label="SLA breaches" value={summary?.sla_breaches ?? 0} />
      </div>
    </AppShell>
  );
}
