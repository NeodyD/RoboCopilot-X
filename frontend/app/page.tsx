import Link from "next/link";
import { ArrowRight, Bot, Cpu, FileCode2, Layers, Network, Workflow, Zap } from "lucide-react";

const features = [
  { icon: FileCode2, title: "ROS2 Node Generator", body: "ament_python packages, launch files, QoS-aware code." },
  { icon: Workflow,  title: "MoveIt2 Tasks",       body: "Pick-and-place, Cartesian, joint goals — ready to plan." },
  { icon: Network,   title: "Nav2 Behavior Trees", body: "Patrol, dock, explore, recovery BTs with one prompt." },
  { icon: Cpu,       title: "URDF",                body: "From description to inertia-correct robot models." },
  { icon: Layers,    title: "Xacro",                body: "Macros, properties, transmissions, and Gazebo plugins." },
  { icon: Bot,       title: "Isaac Sim Scaffolds", body: "USD-aware scene scripts with sensors & articulations." },
  { icon: Zap,       title: "Streaming Workspace", body: "Cursor-style multi-panel UI with Monaco & live SSE." },
];

export default function LandingPage() {
  return (
    <main className="halo">
      {/* ---- NAV ---- */}
      <header className="border-b border-border/60 bg-bg/80 backdrop-blur sticky top-0 z-50">
        <div className="container flex items-center justify-between py-4">
          <div className="flex items-center gap-2">
            <div className="h-7 w-7 rounded-md bg-accent/20 grid place-items-center">
              <Bot className="h-4 w-4 text-accent" />
            </div>
            <span className="font-semibold tracking-tight">RoboCopilot-X</span>
            <span className="text-xs text-fg-muted ml-2 border border-border rounded px-1.5 py-0.5">v0.2.0</span>
          </div>
          <nav className="flex items-center gap-6 text-sm text-fg-muted">
            <Link href="/dashboard" className="hover:text-fg">Dashboard</Link>
            <Link href="/workspace" className="hover:text-fg">Workspace</Link>
            <a href="https://github.com/robocopilot/robocopilot-x" className="hover:text-fg">GitHub</a>
            <Link
              href="/workspace"
              className="bg-accent text-bg font-medium rounded-md px-3 py-1.5 hover:bg-accent/90 transition-colors"
            >
              Open Workspace <ArrowRight className="inline h-3.5 w-3.5 ml-1" />
            </Link>
          </nav>
        </div>
      </header>

      {/* ---- HERO ---- */}
      <section className="container py-20 md:py-28 text-center">
        <div className="inline-flex items-center gap-2 border border-border rounded-full px-3 py-1 text-xs text-fg-muted mb-6">
          <span className="h-1.5 w-1.5 rounded-full bg-accent animate-pulse" />
          ROS2 Humble · MoveIt2 · Nav2 · Isaac Sim 4.x
        </div>
        <h1 className="text-4xl md:text-6xl font-semibold tracking-tight leading-tight max-w-4xl mx-auto">
          The AI copilot built for{" "}
          <span className="text-accent">robotics engineers</span>.
        </h1>
        <p className="mt-5 max-w-2xl mx-auto text-fg-muted text-lg leading-relaxed">
          From URDF design to MoveIt2 plans, Nav2 behavior trees, and Isaac Sim scaffolds —
          turn natural language into production-ready robotics code. Open-source. Local-LLM friendly.
        </p>
        <div className="mt-8 flex items-center justify-center gap-3">
          <Link
            href="/workspace"
            className="bg-accent text-bg font-medium rounded-md px-5 py-2.5 hover:bg-accent/90 transition-colors"
          >
            Open the Workspace
          </Link>
          <a
            href="https://github.com/robocopilot/robocopilot-x"
            className="border border-border rounded-md px-5 py-2.5 hover:bg-bg-subtle transition-colors"
          >
            Star on GitHub
          </a>
        </div>
        <div className="mt-12 mx-auto max-w-3xl rounded-xl border border-border bg-bg-subtle/60 p-5 text-left font-mono text-xs text-fg-muted">
          <span className="text-accent">$</span> curl -N -X POST localhost:8000/api/v1/generate/ros2_node \<br />
          {"  "}-H {'"Content-Type: application/json"'} \<br />
          {"  "}-d {'\'{"prompt": "Subscriber for sensor_msgs/LaserScan that logs the closest range"}\''}
        </div>
      </section>

    {/* ---- FEATURE GRID ---- */}
      <section className="container py-16 border-t border-border/60">
        <h2 className="text-2xl md:text-3xl font-semibold tracking-tight">Built for the entire robotics stack</h2>
        <p className="text-fg-muted mt-2 max-w-2xl">Generators, agents, validators, and a workspace UI — all open-source.</p>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mt-10">
          {features.map(({ icon: Icon, title, body }) => (
            <div key={title} className="border border-border rounded-lg p-5 bg-bg-subtle/40 hover:border-accent/40 transition-colors">
              <Icon className="h-5 w-5 text-accent" />
              <h3 className="mt-3 font-medium">{title}</h3>
              <p className="text-sm text-fg-muted mt-1">{body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ---- ARCHITECTURE BLURB ---- */}
      <section className="container py-16 border-t border-border/60">
        <div className="grid md:grid-cols-2 gap-10 items-start">
          <div>
            <h2 className="text-2xl md:text-3xl font-semibold tracking-tight">Plan → Execute → Critique</h2>
            <p className="text-fg-muted mt-3">
              A small LangGraph loop coordinates deterministic Jinja2 generators with an LLM-as-a-judge critique step.
              No black boxes — every plan step, tool call, and artifact is visible.
            </p>
            <ul className="mt-5 text-sm space-y-2 text-fg-muted">
              <li><span className="text-accent">•</span> OpenAI-compatible: OpenAI, Ollama, vLLM, DeepSeek, Qwen.</li>
              <li><span className="text-accent">•</span> Sandbox-friendly: artifacts land in a single workspace mount.</li>
              <li><span className="text-accent">•</span> Templates are Jinja2 — extend without touching Python.</li>
            </ul>
          </div>
          <pre className="rounded-lg border border-border bg-bg-subtle/50 p-5 text-xs leading-relaxed overflow-x-auto">
{`START → planner → executor → critic → validator → END
                          │
                          ▼
                    tool registry
                      • generate_ros2_node
                      • generate_moveit2_task
                      • generate_nav2_bt
                      • generate_urdf
                      • generate_isaac_scene
                      • workspace_write
                      • ros2_lint`}
          </pre>
        </div>
      </section>

      <footer className="border-t border-border/60 py-10 text-center text-sm text-fg-muted">
        © 2026 RoboCopilot-X Contributors · Apache 2.0 · Built with ❤️ for robots.
      </footer>
    </main>
  );
}