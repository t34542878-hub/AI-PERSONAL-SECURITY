import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        obsidian: "#080E1D",
        navy: "#0D1322",
        "navy-low": "#151B2B",
        "navy-mid": "#191F2F",
        "navy-high": "#242A3A",
        cyan: {
          electric: "#00E5FF",
        },
        violet: {
          neural: "#8B5CF6",
        },
        blue: {
          trust: "#005AC2",
        },
      },
      animation: {
        "orbit-slow": "spin 24s linear infinite",
        "orbit-reverse": "spin 18s linear infinite reverse",
        "pulse-glow": "pulse 3.5s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};

export default config;
