/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          indigo: "#4F46E5",
          purple: "#7C3AED",
          navy: "#101828",
          bg: "#F8FAFC",
          muted: "#64748B",
        },
      },
    },
  },
  plugins: [],
};
