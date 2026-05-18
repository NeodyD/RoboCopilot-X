import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "RoboCopilot-X — LLM copilot for ROS2 & embodied AI",
  description:
    "RoboCopilot-X is an open-source AI copilot for robotics developers. " +
    "Generate ROS2 nodes, MoveIt2 tasks, Nav2 behavior trees, URDF, and Isaac Sim scenes from natural language.",
  metadataBase: new URL("https://robocopilot.dev"),
  openGraph: {
    title: "RoboCopilot-X",
    description: "LLM-powered robotics development copilot.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-bg text-fg antialiased">
        {children}
      </body>
    </html>
  );
}