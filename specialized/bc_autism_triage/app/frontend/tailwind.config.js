/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // BC Children's Hospital / PHSA-inspired professional palette.
        brand: {
          navy: "#003A5D",
          blue: "#00558C",
          sky: "#0091DA",
          teal: "#007A8A",
        },
        signal: {
          likely: "#00558C",
          consider: "#A85D00",
          info: "#5A6672",
        },
        ink: "#1A2733",
        muted: "#5A6672",
        line: "#D7DEE5",
        surface: "#FFFFFF",
        canvas: "#F3F6F9",
      },
      fontFamily: {
        sans: ['"Open Sans"', '"Segoe UI"', "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(16, 42, 67, 0.06), 0 1px 8px rgba(16, 42, 67, 0.05)",
      },
    },
  },
  plugins: [],
};
