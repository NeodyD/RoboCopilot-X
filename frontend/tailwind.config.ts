import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    container: {
      center: true,
      padding: "1rem",
      screens: { "2xl": "1400px" },
    },
    extend: {
      colors: {
        bg: {
          DEFAULT: "hsl(220 14% 7%)",
          subtle: "hsl(220 12% 10%)",
          muted: "hsl(220 10% 13%)",
        },
        border: "hsl(220 8% 22%)",
        accent: {
          DEFAULT: "hsl(160 84% 39%)",
          fg: "hsl(160 84% 80%)",
        },
        fg: {
          DEFAULT: "hsl(210 20% 96%)",
          muted: "hsl(220 8% 65%)",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;