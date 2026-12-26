/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}", "./tests/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        spam: "#dc2626",
        ham: "#16a34a",
      },
    },
  },
  plugins: [],
};