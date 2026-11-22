/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        table: {
          dark: '#08060c',
          wood: '#140e1b',
          rim: '#261833',
        }
      },
      boxShadow: {
        'lamp': '0 0 120px 40px rgba(245, 158, 11, 0.12)',
        'card-table': '0 25px 50px -12px rgba(0, 0, 0, 0.85), 0 0 20px rgba(0, 0, 0, 0.5)',
        'card-lift': '0 35px 60px -15px rgba(0, 0, 0, 0.95), 0 0 30px rgba(99, 102, 241, 0.4)',
      }
    },
  },
  plugins: [],
}
