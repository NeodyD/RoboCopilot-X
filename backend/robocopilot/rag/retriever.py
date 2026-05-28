"""Workspace retriever — search the workspace index for RAG.

Provides keyword-based search over the indexed workspace. Searches across
file paths, symbols, topics, services, message types, and snippets.
Results are ranked by relevance (exact match > partial match > snippet match).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..logging import get_logger
from .indexer import Index, WorkspaceIndexer

log = get_logger("rag.retriever")


@dataclass(slots=True)
class SearchResult:
    """A single search result with relevance score."""

    path: str
    language: str
    score: float
    match_type: str  # "symbol", "topic", "path", "snippet", "service", "message_type"
    matched_text: str
    snippet: str = ""
    topics: list[dict[str, str]] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)


class WorkspaceRetriever:
    """Search the workspace index for relevant files and context.

    The retriever maintains an in-memory index that can be rebuilt on demand.
    It supports:
        - Keyword search (exact and fuzzy)
        - Topic-based search (find files that publish/subscribe to a topic)
        - Symbol search (find class/function definitions)
        - Package-level search (find all files in a package)
    """

    def __init__(self, workspace_dir: Path) -> None:
        self._workspace_dir = workspace_dir
        self._index: Index | None = None
        self._indexer = WorkspaceIndexer(workspace_dir)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def ensure_index(self) -> Index:
        """Build the index if not already built, then return it."""
        if self._index is None:
            self._index = self._indexer.build_index()
        return self._index

    def reindex(self) -> Index:
        """Force a rebuild of the index."""
        self._index = self._indexer.build_index()
        return self._index

    def search(
        self,
        query: str,
        *,
        top_k: int = 10,
        search_types: list[str] | None = None,
    ) -> list[SearchResult]:
        """Search the workspace index for files matching the query.

        Args:
            query: Search query string (supports multiple words).
            top_k: Maximum number of results to return.
            search_types: Optional filter on match types
                ("symbol", "topic", "path", "snippet", "service", "message_type").
        """
        idx = self.ensure_index()
        if not idx.files:
            return []

        results: list[SearchResult] = []
        words = [w.lower() for w in query.split() if w]

        for file_entry in idx.files:
            file_results = self._score_file(file_entry, words, search_types)
            results.extend(file_results)

        # Sort by score descending, take top_k
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    def search_by_topic(self, topic_name: str, *, top_k: int = 10) -> list[SearchResult]:
        """Find files that publish or subscribe to a specific topic."""
        return self.search(
            topic_name,
            top_k=top_k,
            search_types=["topic"],
        )

    def get_package_context(self, package_name: str) -> dict[str, Any]:
        """Get full context for a ROS2 package (all files, topics, deps)."""
        idx = self.ensure_index()
        pkg_info = idx.packages.get(package_name)
        if not pkg_info:
            return {"package": package_name, "found": False}

        # Collect all files belonging to this package
        pkg_files = [
            f
            for f in idx.files
            if f["path"].startswith(package_name + "/")
            or f["path"].startswith(pkg_info.get("path", "") + "/")
        ]

        # Aggregate topics across all files
        all_topics: list[dict[str, str]] = []
        for f in pkg_files:
            all_topics.extend(f.get("topics", []))

        return {
            "package": package_name,
            "found": True,
            "info": pkg_info,
            "files": [f["path"] for f in pkg_files],
            "topics": all_topics,
        }

    def load_index_json(self, json_str: str) -> None:
        """Load a pre-built index from a JSON string."""
        data = json.loads(json_str)
        self._index = Index(
            version=data.get("version", 1),
            root=data.get("root", ""),
            indexed_at=data.get("indexed_at", ""),
            packages=data.get("packages", {}),
            files=data.get("files", []),
        )
        log.info(
            f"Loaded index from JSON: {len(self._index.packages)} packages, {len(self._index.files)} files"
        )

    # ------------------------------------------------------------------
    # Scoring
    # ------------------------------------------------------------------

    def _score_file(  # noqa: PLR0912
        self,
        file_entry: dict[str, Any],
        words: list[str],
        search_types: list[str] | None,
    ) -> list[SearchResult]:
        """Score a single file against the search words."""
        results: list[SearchResult] = []
        path = file_entry["path"]
        language = file_entry.get("language", "plaintext")
        snippet = file_entry.get("snippet", "")
        topics = file_entry.get("topics", [])
        symbols = file_entry.get("symbols", [])

        # 1. Path match (high score)
        if search_types is None or "path" in search_types:
            path_lower = path.lower()
            score = self._word_match_score(words, path_lower)
            if score > 0:
                results.append(
                    SearchResult(
                        path=path,
                        language=language,
                        score=score * 1.0,
                        match_type="path",
                        matched_text=path,
                        snippet=snippet,
                        topics=topics,
                        symbols=symbols,
                    )
                )

        # 2. Symbol match (high score)
        if search_types is None or "symbol" in search_types:
            for sym in symbols:
                sym_lower = sym.lower()
                score = self._word_match_score(words, sym_lower)
                if score > 0:
                    results.append(
                        SearchResult(
                            path=path,
                            language=language,
                            score=score * 0.9,
                            match_type="symbol",
                            matched_text=sym,
                            snippet=snippet,
                            topics=topics,
                            symbols=symbols,
                        )
                    )

        # 3. Topic match (high score)
        if search_types is None or "topic" in search_types:
            for topic in topics:
                topic_str = (
                    f"{topic.get('name', '')} {topic.get('type', '')} {topic.get('role', '')}"
                )
                score = self._word_match_score(words, topic_str.lower())
                if score > 0:
                    results.append(
                        SearchResult(
                            path=path,
                            language=language,
                            score=score * 0.95,
                            match_type="topic",
                            matched_text=topic_str,
                            snippet=snippet,
                            topics=topics,
                            symbols=symbols,
                        )
                    )

        # 4. Service match
        if search_types is None or "service" in search_types:
            for svc in file_entry.get("services", []):
                score = self._word_match_score(words, svc.lower())
                if score > 0:
                    results.append(
                        SearchResult(
                            path=path,
                            language=language,
                            score=score * 0.9,
                            match_type="service",
                            matched_text=svc,
                            snippet=snippet,
                            topics=topics,
                            symbols=symbols,
                        )
                    )

        # 5. Message type match
        if search_types is None or "message_type" in search_types:
            for mt in file_entry.get("message_types", []):
                mt_str = " ".join(mt) if isinstance(mt, (list, tuple)) else str(mt)
                score = self._word_match_score(words, mt_str.lower())
                if score > 0:
                    results.append(
                        SearchResult(
                            path=path,
                            language=language,
                            score=score * 0.85,
                            match_type="message_type",
                            matched_text=mt_str,
                            snippet=snippet,
                            topics=topics,
                            symbols=symbols,
                        )
                    )

        # 6. Snippet match (lower score, broader context)
        if search_types is None or "snippet" in search_types:
            snippet_lower = snippet.lower()
            score = self._word_match_score(words, snippet_lower) * 0.5
            if score > 0:
                # Find the best matching line
                best_line = ""
                for line in snippet.splitlines():
                    line_score = self._word_match_score(words, line.lower())
                    if line_score > self._word_match_score(words, best_line.lower()):
                        best_line = line
                results.append(
                    SearchResult(
                        path=path,
                        language=language,
                        score=score,
                        match_type="snippet",
                        matched_text=best_line.strip(),
                        snippet=snippet,
                        topics=topics,
                        symbols=symbols,
                    )
                )

        return results

    @staticmethod
    def _word_match_score(words: list[str], text: str) -> float:
        """Score how well the words match the text.

        Returns a score in [0, 1]:
            - 1.0 if all words have exact matches
            - Partial score if some words match
            - 0.0 if no words match
        """
        if not words:
            return 0.0
        matched = 0
        for w in words:
            if w in text:
                matched += 1
            elif re.search(rf"\b{re.escape(w[:3])}", text):  # fuzzy prefix match
                matched += 0.5
        return matched / len(words)
