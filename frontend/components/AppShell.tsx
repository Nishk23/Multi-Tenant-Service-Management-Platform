"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { apiFetch, clearToken, User } from "@/lib/api";

const navItems = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/services", label: "Services" },
  { href: "/incidents", label: "Incidents" },
  { href: "/audit-logs", label: "Audit Logs" }
];

export function AppShell({ children }: Readonly<{ children: React.ReactNode }>) {
  const pathname = usePathname();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    let isMounted = true;
    apiFetch<User>("/auth/me")
      .then((currentUser) => {
        if (isMounted) {
          setUser(currentUser);
        }
      })
      .catch(() => {
        clearToken();
        router.replace("/login");
      });
    return () => {
      isMounted = false;
    };
  }, [router]);

  function logout() {
    clearToken();
    router.replace("/login");
  }

  return (
    <div className="min-h-screen bg-[#eef2f7]">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-line bg-white px-5 py-6 md:block">
        <div className="mb-8">
          <p className="text-sm font-semibold uppercase tracking-wide text-brand">ServiceOps</p>
          <h1 className="mt-2 text-xl font-semibold text-ink">Management Platform</h1>
        </div>
        <nav className="space-y-1">
          {navItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`block rounded-md px-3 py-2 text-sm font-medium ${
                pathname === item.href ? "bg-brand text-white" : "text-slate-700 hover:bg-panel"
              }`}
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </aside>
      <div className="md:pl-64">
        <header className="sticky top-0 z-10 border-b border-line bg-white/95 px-5 py-4 backdrop-blur">
          <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <nav className="flex gap-2 overflow-x-auto md:hidden">
              {navItems.map((item) => (
                <Link key={item.href} href={item.href} className="rounded-md border border-line px-3 py-2 text-sm">
                  {item.label}
                </Link>
              ))}
            </nav>
            <div>
              <p className="text-sm text-slate-500">{user ? `${user.full_name} · ${user.role}` : "Loading user"}</p>
            </div>
            <button
              type="button"
              onClick={logout}
              className="w-fit rounded-md border border-line px-3 py-2 text-sm font-medium text-slate-700 hover:bg-panel"
            >
              Sign out
            </button>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-5 py-8">{children}</main>
      </div>
    </div>
  );
}
