"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { PageHeader } from "@/components/PageHeader";
import { apiFetch, Incident, Service, User } from "@/lib/api";

const priorities = ["P1", "P2", "P3", "P4"];

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [users, setUsers] = useState<User[]>([]);

  async function load() {
    const [incidentRows, serviceRows, userRows] = await Promise.all([
      apiFetch<Incident[]>("/incidents"),
      apiFetch<Service[]>("/services"),
      apiFetch<User[]>("/users").catch(() => [])
    ]);
    setIncidents(incidentRows);
    setServices(serviceRows);
    setUsers(userRows);
  }

  useEffect(() => {
    load();
  }, []);

  async function createIncident(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await apiFetch<Incident>("/incidents", {
      method: "POST",
      body: JSON.stringify({
        service_id: form.get("service_id"),
        title: form.get("title"),
        description: form.get("description"),
        priority: form.get("priority"),
        assigned_to: form.get("assigned_to") || null
      })
    });
    event.currentTarget.reset();
    await load();
  }

  async function resolveIncident(id: string) {
    await apiFetch<Incident>(`/incidents/${id}/resolve`, { method: "POST" });
    await load();
  }

  async function assignIncident(id: string, assignedTo: string) {
    if (!assignedTo) {
      return;
    }
    await apiFetch<Incident>(`/incidents/${id}/assign`, {
      method: "POST",
      body: JSON.stringify({ assigned_to: assignedTo })
    });
    await load();
  }

  return (
    <AppShell>
      <PageHeader title="Incidents" subtitle="Create, assign, and resolve tenant-scoped incidents." />
      <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
        <form onSubmit={createIncident} className="h-fit rounded-lg border border-line bg-white p-5">
          <h3 className="text-base font-semibold text-ink">Create incident</h3>
          <div className="mt-4 space-y-3">
            <select name="service_id" required className="w-full rounded-md border border-line px-3 py-2">
              <option value="">Service</option>
              {services.map((service) => (
                <option key={service.id} value={service.id}>
                  {service.name}
                </option>
              ))}
            </select>
            <input name="title" required placeholder="Incident title" className="w-full rounded-md border border-line px-3 py-2" />
            <textarea
              name="description"
              placeholder="Description"
              className="min-h-24 w-full rounded-md border border-line px-3 py-2"
            />
            <select name="priority" defaultValue="P3" className="w-full rounded-md border border-line px-3 py-2">
              {priorities.map((priority) => (
                <option key={priority}>{priority}</option>
              ))}
            </select>
            <select name="assigned_to" className="w-full rounded-md border border-line px-3 py-2">
              <option value="">Unassigned</option>
              {users.map((user) => (
                <option key={user.id} value={user.id}>
                  {user.full_name}
                </option>
              ))}
            </select>
          </div>
          <button type="submit" className="mt-4 w-full rounded-md bg-brand px-4 py-2 text-sm font-semibold text-white">
            Create
          </button>
        </form>
        <section className="space-y-3">
          {incidents.map((incident) => (
            <article key={incident.id} className="rounded-lg border border-line bg-white p-4">
              <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
                <div>
                  <h3 className="font-semibold text-ink">{incident.title}</h3>
                  <p className="mt-1 text-sm text-slate-600">
                    {incident.priority} · {incident.status}
                    {incident.is_response_breached || incident.is_resolution_breached ? " · SLA breach" : ""}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <select
                    defaultValue=""
                    onChange={(event) => assignIncident(incident.id, event.target.value)}
                    className="rounded-md border border-line px-3 py-2 text-sm"
                  >
                    <option value="">Assign</option>
                    {users.map((user) => (
                      <option key={user.id} value={user.id}>
                        {user.full_name}
                      </option>
                    ))}
                  </select>
                  <button
                    type="button"
                    onClick={() => resolveIncident(incident.id)}
                    className="rounded-md bg-success px-3 py-2 text-sm font-semibold text-white"
                  >
                    Resolve
                  </button>
                </div>
              </div>
            </article>
          ))}
        </section>
      </div>
    </AppShell>
  );
}
