"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { apiFetch, Service, User } from "@/lib/api";

const criticalities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

export default function ServicesPage() {
  const [services, setServices] = useState<Service[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    const [serviceRows, userRows] = await Promise.all([
      apiFetch<Service[]>("/services"),
      apiFetch<User[]>("/users").catch(() => [])
    ]);
    setServices(serviceRows);
    setUsers(userRows);
  }

  useEffect(() => {
    load().catch((err) => setError(err instanceof Error ? err.message : "Unable to load services"));
  }, []);

  async function createService(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await apiFetch<Service>("/services", {
      method: "POST",
      body: JSON.stringify({
        name: form.get("name"),
        description: form.get("description"),
        owner_id: form.get("owner_id"),
        criticality: form.get("criticality"),
        sla_response_minutes: Number(form.get("sla_response_minutes")),
        sla_resolution_minutes: Number(form.get("sla_resolution_minutes"))
      })
    });
    event.currentTarget.reset();
    await load();
  }

  return (
    <AppShell>
      <PageHeader title="Services" subtitle="Business services, owners, criticality, and SLA targets." />
      <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
        <form onSubmit={createService} className="h-fit rounded-lg border border-line bg-white p-5">
          <h3 className="text-base font-semibold text-ink">Create service</h3>
          <div className="mt-4 space-y-3">
            <input name="name" required placeholder="Service name" className="w-full rounded-md border border-line px-3 py-2" />
            <textarea
              name="description"
              placeholder="Description"
              className="min-h-24 w-full rounded-md border border-line px-3 py-2"
            />
            <select name="owner_id" required className="w-full rounded-md border border-line px-3 py-2">
              <option value="">Owner</option>
              {users.map((user) => (
                <option key={user.id} value={user.id}>
                  {user.full_name}
                </option>
              ))}
            </select>
            <select name="criticality" defaultValue="MEDIUM" className="w-full rounded-md border border-line px-3 py-2">
              {criticalities.map((criticality) => (
                <option key={criticality}>{criticality}</option>
              ))}
            </select>
            <div className="grid grid-cols-2 gap-3">
              <input
                name="sla_response_minutes"
                required
                type="number"
                min="1"
                placeholder="Response min"
                className="w-full rounded-md border border-line px-3 py-2"
              />
              <input
                name="sla_resolution_minutes"
                required
                type="number"
                min="1"
                placeholder="Resolve min"
                className="w-full rounded-md border border-line px-3 py-2"
              />
            </div>
          </div>
          <button type="submit" className="mt-4 w-full rounded-md bg-brand px-4 py-2 text-sm font-semibold text-white">
            Create
          </button>
        </form>
        <section className="rounded-lg border border-line bg-white">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-line bg-panel text-slate-600">
                <tr>
                  <th className="px-4 py-3">Name</th>
                  <th className="px-4 py-3">Criticality</th>
                  <th className="px-4 py-3">Response SLA</th>
                  <th className="px-4 py-3">Resolution SLA</th>
                </tr>
              </thead>
              <tbody>
                {services.map((service) => (
                  <tr key={service.id} className="border-b border-line last:border-0">
                    <td className="px-4 py-3 font-medium text-ink">{service.name}</td>
                    <td className="px-4 py-3">{service.criticality}</td>
                    <td className="px-4 py-3">{service.sla_response_minutes}m</td>
                    <td className="px-4 py-3">{service.sla_resolution_minutes}m</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {error ? <p className="px-4 py-3 text-sm text-risk">{error}</p> : null}
        </section>
      </div>
    </AppShell>
  );
}
