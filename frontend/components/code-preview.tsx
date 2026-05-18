"use client";

import dynamic from "next/dynamic";
import type { FileArtifact } from "@/lib/api";

const MonacoEditor = dynamic(
  () => import("@monaco-editor/react").then((m) => m.default),
  { ssr: false },
);

const LANG_MAP: Record<string, string> = {
  python: "python",
  py: "python",
  xml: "xml",
  yaml: "yaml",
  yml: "yaml",
  markdown: "markdown",
  md: "markdown",
  json: "json",
  bash: "shell",
  sh: "shell",
};

export function CodePreview({ file }: { file?: FileArtifact }) {
  if (!file) {
    return (
      <div className="grid place-items-center h-full text-fg-muted text-sm">
        Select a file from the tree to preview.
      </div>
    );
  }
  return (
    <div className="h-full flex flex-col">
      <div className="px-3 py-2 border-b border-border text-xs font-mono text-fg-muted bg-bg-subtle/60">
        {file.path}
      </div>
      <div className="flex-1">
        <MonacoEditor
          height="100%"
          theme="vs-dark"
          language={LANG_MAP[file.language] ?? "plaintext"}
          value={file.content}
          options={{
            readOnly: false,
            minimap: { enabled: false },
            fontFamily: "JetBrains Mono, Menlo, monospace",
            fontSize: 13,
            scrollBeyondLastLine: false,
          }}
        />
      </div>
    </div>
  );
}