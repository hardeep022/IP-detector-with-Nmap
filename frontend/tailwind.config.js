/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        soc: {
          bg: '#0a0d14',
          card: '#111622',
          cardHover: '#171e2e',
          border: '#1e293b',
          accent: '#3b82f6',
          accentHover: '#2563eb',
          cyan: '#06b6d4',
          red: '#ef4444',
          orange: '#f97316',
          yellow: '#eab308',
          green: '#10b981'
        }
      }
    },
  },
  plugins: [],
}
