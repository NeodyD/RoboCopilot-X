# RoboCopilot-X Frontend

Next.js 14 (app router) + TypeScript + TailwindCSS + Monaco Editor +
shadcn/ui primitives.

## Dev

```bash
pnpm install   # or npm install
pnpm dev       # http://localhost:3000
```

Pages:

- `/`           — landing page
- `/dashboard`  — health + recent activity
- `/workspace`  — Cursor-style chat + file tree + Monaco preview

Set `NEXT_PUBLIC_API_BASE` (defaults to `http://localhost:8000`) to point at the FastAPI backend.