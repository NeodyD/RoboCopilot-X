"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { fetchHealth } from "@/lib/api";
import { Activity, Cpu, FileCode2, Workflow } from "lucide-react";

type Health = { status: string; version: string; llm_provider: string; llm_model: string };

const recent = [
  { kind: "ros2_node",  prompt: "Subscriber for /scan (LaserScan)",        when: "2 minutes ago" },
  { kind: "moveit2",    prompt: "Panda pick-and-place at (0.4, 0, 0.2)",   when: "12 minutes ago" },
  { kind: "nav2_bt",    prompt: "Patrol BT over 4 kitchen waypoints",       when: "1 hour ago" },
  { kind: "urdf",       prompt: "2-link planar arm",                        when: "3 hours ago" },
];

export default function DashboardPage() {
  const [health, setHealth] = useState<Health | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    fetchHealth().then(setHealth).catch((e) => setErr(String(e)));
  }, []);

  return (
    <main className="container py-10">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-semibold">Dashboard</h1>
          <p className="text-fg-muted text-sm mt-1">Project status and recent activity.</p>
        </div>
        <Link href="/workspace" className="bg-accent text-bg font-medium rounded-md px-4 py-2 hover:bg-accent/90 transition-colors">
          Open Workspace →
        </Link>
      </div>

      {/* ---- Health cards ---- */}
      <section className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {[
          { label: "Status",   value: health?.status ?? (err ? "down" : "…"), icon: Activity },
          { label: "Version",  value: health?.version ?? "…",                 icon: FileCode2 },
          { label: "Provider", value: health?.llm_provider ?? "…",            icon: Cpu },
          { label: "Model",    value: health?.llm_model ?? "…",               icon: Workflow },
        ].map(({ label, value, icon: Icon }) => (
          <div key={label} className="border border-border rounded-lg p-4 bg-bg-subtle/40">
            <div className="flex items-center justify-between text-fg-muted text-xs">
              <span className="uppercase tracking-wide">{label}</span>
              <Icon className="h-4 w-4" />
            </div>
            <div className="mt-2 text-lg font-medium font-mono">{value}</div>
          </div>
        ))}
      </section>

      {err && <p className="mt-4 text-red-400 text-sm">Backend unreachable: {err}</p>}

      {/* ---- Recent activity ---- */}
      <section className="mt-10">
        <h2 className="text-lg font-medium mb-4">Recent generations</h2>
        <div className="border border-border rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-bg-muted text-fg-muted">
              <tr>
                <th className="text-left px-4 py-2 font-medium">Kind</th>
                <th className="text-left px-4 py-2 font-medium">Prompt</th>
                <th className="text-left px-4 py-2 font-medium">When</th>
              </tr>
            </thead>
            <tbody>
              {recent.map((r) => (
                <tr key={r.prompt} className="border-t border-border/60">
                  <td className="px-4 py-2 font-mono text-xs">{r.kind}</td>
                  <td className="px-4 py-2">{r.prompt}</td>
                  <td className="px-4 py-2 text-fg-muted">{r.when}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}