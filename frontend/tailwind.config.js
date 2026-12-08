/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#FFF7ED", 100: "#FFEDD5", 200: "#FED7AA", 300: "#FDBA74",
          400: "#FB923C", 500: "#F97316", 600: "#EA580C", 700: "#C2410C",
          800: "#9A3412", 900: "#7C2D12",
        },
        navy: {
          50: "#EEF1F8", 100: "#D6DCEA", 200: "#AAB6D1", 300: "#7C8CAF",
          400: "#4E5D85", 500: "#324066", 600: "#212D4B", 700: "#182140",
          800: "#111832", 850: "#0D1329", 900: "#0A0F22", 950: "#060A16",
        },
        pitch: { 50: "#EAFBF3", 100: "#CDF5E2", 400: "#3BC488", 500: "#22C55E", 600: "#158A5B" },
        amber: { 50: "#FFF8E6", 100: "#FEEFC2", 400: "#FBBF24", 500: "#F2AB0D", 600: "#C98505" },
        cherry: { 50: "#FDEDEC", 400: "#F87171", 500: "#EF4444", 600: "#C43226" },
      },
      fontFamily: {
        display: ["'Inter'", "system-ui", "sans-serif"],
        sans: ["'Inter'", "system-ui", "sans-serif"],
      },
      backgroundImage: {
        "hero-glow": "radial-gradient(60% 60% at 50% 30%, rgba(249,115,22,0.30) 0%, rgba(6,10,22,0) 70%)",
      },
    },
  },
  plugins: [],
}
