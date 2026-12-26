/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Geist"', "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ['"Geist Mono"', "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        surface: {
          obsidian: "#000000",
          void: "#181818",
          panel: "#1F1F1F",
          elevated: "#272727",
          hover: "#313131",
          warm: "#131209",
        },
        amber: {
          glow: "#e8a849",
        },
      },
      transitionTimingFunction: {
        echo: "cubic-bezier(0.22, 1, 0.36, 1)",
      },
    },
  },
  plugins: [],
};
