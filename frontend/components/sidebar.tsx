"use client";

import { Bot, Cpu, FileCode2, Layers, Network, Workflow } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

export type GeneratorChoice = {
  id: "ros2_node" | "moveit2" | "nav2_bt" | "urdf" | "xacro" | "isaac_scene" | "chat";
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  hint: string;
};

export const CHOICES: GeneratorChoice[] = [
  { id: "chat",        label: "Chat",            icon: Bot,        hint: "Ask anything robotics." },
  { id: "ros2_node",   label: "ROS2 Node",       icon: FileCode2,  hint: "ament_python package." },
  { id: "moveit2",     label: "MoveIt2 Task",    icon: Workflow,   hint: "Pick & place / Cartesian." },
  { id: "nav2_bt",     label: "Nav2 BT",         icon: Network,    hint: "Behavior trees." },
  { id: "urdf",        label: "URDF",            icon: Cpu,        hint: "URDF/Xacro scaffold." },
  { id: "xacro",       label: "Xacro",           icon: Layers,     hint: "Xacro macros & plugins." },
  { id: "isaac_scene", label: "Isaac Sim",       icon: Bot,        hint: "USD scene script." },
];

export function Sidebar({
  active,
  onSelect,
}: {
  active: GeneratorChoice["id"];
  onSelect: (id: GeneratorChoice["id"]) => void;
}) {
  return (
    <aside className="w-60 shrink-0 border-r border-border bg-bg-subtle/40 flex flex-col">
      <div className="px-4 py-4 border-b border-border flex items-center gap-2">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-7 w-7 rounded-md bg-accent/20 grid place-items-center">
            <Bot className="h-4 w-4 text-accent" />
          </div>
          <span className="font-semibold tracking-tight text-sm">RoboCopilot-X</span>
        </Link>
      </div>
      <nav className="p-2 flex-1 overflow-y-auto">
        <div className="text-xs uppercase tracking-wide text-fg-muted px-2 py-2">Generators</div>
        {CHOICES.map(({ id, label, icon: Icon, hint }) => (
          <button
            key={id}
            type="button"
            onClick={() => onSelect(id)}
            className={cn(
              "w-full text-left rounded-md px-2 py-2 flex items-start gap-2 text-sm transition-colors",
              active === id
                ? "bg-accent/15 text-fg ring-1 ring-accent/30"
                : "hover:bg-bg-muted text-fg-muted hover:text-fg"
            )}
          >
            <Icon className="h-4 w-4 mt-0.5" />
            <div>
              <div className="font-medium leading-none">{label}</div>
              <div className="text-xs text-fg-muted mt-0.5">{hint}</div>
            </div>
          </button>
        ))}
      </nav>
      <div className="p-3 border-t border-border text-xs text-fg-muted">
        <div>v0.2.0</div>
        <Link href="https://github.com/robocopilot/robocopilot-x" className="hover:text-fg">GitHub →</Link>
      </div>
    </aside>
  );
}