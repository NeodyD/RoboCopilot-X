/**
 * Typed API client for RoboCopilot-X.
 * Server-Sent-Events are handled via the native fetch + ReadableStream API.
 */
import { API_BASE } from "./utils";

export type FileArtifact = {
  path: string;
  language: string;
  content: string;
};

export type GenerateResponse = {
  artifacts: FileArtifact[];
  summary: string;
  notes: string[];
  elapsed_ms: number;
};

export type GeneratorKind =
  | "ros2_node"
  | "moveit2"
  | "nav2_bt"
  | "urdf"
  | "isaac_scene"
  | "xacro";

export async function callGenerator(
  kind: GeneratorKind,
  prompt: string,
  options: Record<string, unknown> = {}
): Promise<GenerateResponse> {
  const res = await fetch(`${API_BASE}/api/v1/generate/${kind}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt, options }),
  });
  if (!res.ok) {
    throw new Error(`Generator ${kind} failed: HTTP ${res.status} — ${await res.text()}`);
  }
  return (await res.json()) as GenerateResponse;
}

export type ChatChunk =
  | { type: "delta"; content: string }
  | { type: "done" }
  | { type: "error"; message: string };

export async function* streamChat(
  messages: { role: string; content: string }[],
  opts: { model?: string; temperature?: number } = {}
): AsyncGenerator<ChatChunk> {
  const res = await fetch(`${API_BASE}/api/v1/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
    body: JSON.stringify({ messages, stream: true, ...opts }),
  });
  if (!res.ok || !res.body) {
    throw new Error(`Chat stream failed: HTTP ${res.status}`);
  }
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";
    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed.startsWith("data:")) continue;
      const payload = trimmed.slice(5).trim();
      if (!payload) continue;
      try {
        yield JSON.parse(payload) as ChatChunk;
      } catch {
        // skip malformed chunks
      }
    }
  }
}

export async function fetchHealth(): Promise<{
  status: string;
  version: string;
  llm_provider: string;
  llm_model: string;
}> {
  const res = await fetch(`${API_BASE}/api/v1/health`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return (await res.json()) as never;
}