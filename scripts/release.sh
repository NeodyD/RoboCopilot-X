#!/usr/bin/env bash
# Cut a release. Usage: scripts/release.sh 0.2.0
set -euo pipefail

VERSION="${1:?Usage: $0 <version>}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Bumping backend pyproject.toml → $VERSION"
sed -i.bak -E "s/^version = \".*\"/version = \"$VERSION\"/" backend/pyproject.toml && rm backend/pyproject.toml.bak

echo "==> Bumping frontend package.json → $VERSION"
sed -i.bak -E "s/\"version\": \".*\"/\"version\": \"$VERSION\"/" frontend/package.json && rm frontend/package.json.bak

echo "==> Committing & tagging"
git add backend/pyproject.toml frontend/package.json
git commit -m "chore(release): v$VERSION"
git tag -a "v$VERSION" -m "Release v$VERSION"
echo "==> Run: git push origin main --tags"