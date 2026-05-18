"use client";

import { FileText, FolderOpen, File } from "lucide-react";
import { cn } from "@/lib/utils";
import type { FileArtifact } from "@/lib/api";

type TreeNode = { name: string; children: TreeNode[]; file?: FileArtifact };

function buildTree(artifacts: FileArtifact[]): TreeNode {
  const root: TreeNode = { name: "", children: [] };
  for (const a of artifacts) {
    const parts = a.path.split("/").filter(Boolean);
    let cur = root;
    parts.forEach((part, i) => {
      let next = cur.children.find((c) => c.name === part);
      if (!next) {
        next = { name: part, children: [] };
        cur.children.push(next);
      }
      if (i === parts.length - 1) next.file = a;
      cur = next;
    });
  }
  return root;
}

function NodeView({
  node,
  depth,
  selected,
  onSelect,
}: {
  node: TreeNode;
  depth: number;
  selected?: string;
  onSelect: (f: FileArtifact) => void;
}) {
  return (
    <ul className="text-sm">
      {node.children.map((c) => {
        const isFile = !!c.file;
        const active = isFile && selected === c.file!.path;
        return (
          <li key={c.name}>
            <button
              type="button"
              onClick={() => isFile && onSelect(c.file!)}
              className={cn(
                "w-full text-left flex items-center gap-2 py-1 px-2 rounded hover:bg-bg-muted",
                active && "bg-accent/15 text-fg",
              )}
              style={{ paddingLeft: 8 + depth * 14 }}
            >
              {isFile ? (
                <FileText className="h-3.5 w-3.5 text-fg-muted" />
              ) : (
                <FolderOpen className="h-3.5 w-3.5 text-accent" />
              )}
              <span className="truncate">{c.name}</span>
            </button>
            {c.children.length > 0 && (
              <NodeView node={c} depth={depth + 1} selected={selected} onSelect={onSelect} />
            )}
          </li>
        );
      })}
    </ul>
  );
}

export function FileTree({
  artifacts,
  selectedPath,
  onSelect,
}: {
  artifacts: FileArtifact[];
  selectedPath?: string;
  onSelect: (f: FileArtifact) => void;
}) {
  if (artifacts.length === 0) {
    return (
      <div className="p-4 text-sm text-fg-muted flex items-center gap-2">
        <File className="h-4 w-4" />
        No artifacts yet. Run a generator to populate.
      </div>
    );
  }
  const tree = buildTree(artifacts);
  return (
    <div className="p-2 overflow-y-auto h-full">
      <NodeView node={tree} depth={0} selected={selectedPath} onSelect={onSelect} />
    </div>
  );
}