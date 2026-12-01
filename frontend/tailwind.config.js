/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: { brand: { 50: '#12302f', 100: '#17413e', 600: '#37c8b7', 700: '#55d7c7', 900: '#8fe8dc' } },
      fontFamily: { sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'Roboto', 'Noto Sans Devanagari', 'sans-serif'] },
    },
  },
  plugins: [],
}
