"use client";

import { useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Send, Loader2, Sparkles } from "lucide-react";
import {
  callGenerator,
  streamChat,
  type FileArtifact,
  type GeneratorKind,
} from "@/lib/api";
import { cn } from "@/lib/utils";

export type ChatMessage = { role: "user" | "assistant"; content: string };

const PLACEHOLDERS: Record<string, string> = {
  chat:        "Ask anything about ROS2, MoveIt2, Nav2, URDF, or Isaac Sim…",
  ros2_node:   "Describe the ROS2 node: e.g. 'Subscriber for /scan (LaserScan) logging closest range.'",
  moveit2:     "Describe the MoveIt2 task: e.g. 'Panda pick-and-place at (0.4, 0, 0.2).'",
  nav2_bt:     "Describe the Nav2 BT: e.g. 'Patrol 4 rooms with recovery.'",
  urdf:        "Describe the robot: e.g. '2-link planar arm, both revolute around Z.'",
  xacro:       "Describe the Xacro file: e.g. '6-DOF arm with macros, transmissions, and Gazebo ros2_control plugin.'",
  isaac_scene: "Describe the Isaac scene: e.g. 'Dual Franka arms with a cube between them.'",
};

export function ChatPanel({
  mode,
  onArtifacts,
}: {
  mode: GeneratorChoiceId;
  onArtifacts: (a: FileArtifact[]) => void;
}) {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [busy, setBusy] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  const scrollToEnd = () =>
    requestAnimationFrame(() =>
      endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }),
    );

  async function submit() {
    if (!input.trim() || busy) return;
    const userMsg: ChatMessage = { role: "user", content: input.trim() };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setBusy(true);
    scrollToEnd();

    try {
      if (mode === "chat") {
        // Streaming chat
        let assistant = "";
        setMessages((m) => [...m, { role: "assistant", content: "" }]);
        for await (const chunk of streamChat(
          [...messages, userMsg].map((m) => ({ role: m.role, content: m.content })),
        )) {
          if (chunk.type === "delta") {
            assistant += chunk.content;
            setMessages((m) => {
              const copy = [...m];
              copy[copy.length - 1] = { role: "assistant", content: assistant };
              return copy;
            });
            scrollToEnd();
          } else if (chunk.type === "error") {
            assistant += `\n\n**Error:** ${chunk.message}`;
            setMessages((m) => {
              const copy = [...m];
              copy[copy.length - 1] = { role: "assistant", content: assistant };
              return copy;
            });
          }
        }
      } else {
        // Generator call
        const resp = await callGenerator(mode as GeneratorKind, userMsg.content);
        onArtifacts(resp.artifacts);
        const md =
          `**${resp.summary}**\n\nProduced ${resp.artifacts.length} file(s) in ${resp.elapsed_ms.toFixed(0)} ms.` +
          (resp.notes.length ? `\n\n${resp.notes.map((n) => `- ${n}`).join("\n")}` : "");
        setMessages((m) => [...m, { role: "assistant", content: md }]);
        scrollToEnd();
      }
    } catch (err) {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: `**Request failed:** ${(err as Error).message}` },
      ]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-fg-muted text-sm flex items-start gap-2">
            <Sparkles className="h-4 w-4 mt-0.5 text-accent" />
            <span>Try: <em>{PLACEHOLDERS[mode]}</em></span>
          </div>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            className={cn(
              "rounded-md px-3 py-2 text-sm leading-relaxed border",
              m.role === "user"
                ? "border-accent/30 bg-accent/5"
                : "border-border bg-bg-subtle/40",
            )}
          >
            <div className="text-xs text-fg-muted mb-1">{m.role === "user" ? "You" : "RoboCopilot-X"}</div>
            <div className="prose prose-invert max-w-none prose-sm prose-pre:bg-bg-muted prose-code:text-accent-fg">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content || "…"}</ReactMarkdown>
            </div>
          </div>
        ))}
        <div ref={endRef} />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
        className="border-t border-border p-3 flex gap-2"
      >
        <textarea
          rows={2}
          value={input}
          placeholder={PLACEHOLDERS[mode]}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
              e.preventDefault();
              submit();
            }
          }}
          className="flex-1 resize-none rounded-md bg-bg-muted border border-border px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-accent/60"
        />
        <button
          type="submit"
          disabled={busy || !input.trim()}
          className="bg-accent text-bg font-medium rounded-md px-4 py-2 disabled:opacity-50 hover:bg-accent/90 transition-colors flex items-center gap-1.5"
        >
          {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          Send
        </button>
      </form>
    </div>
  );
}

export type GeneratorChoiceId =
  | "chat"
  | "ros2_node"
  | "moveit2"
  | "nav2_bt"
  | "urdf"
  | "xacro"
  | "isaac_scene";