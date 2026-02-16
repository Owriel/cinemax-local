/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Paleta oscura tipo Netflix/Apple TV
        fondo: {
          DEFAULT: '#0a0a0a',
          card: '#141414',
          elevado: '#1a1a1a',
          hover: '#222222',
        },
        acento: {
          DEFAULT: '#e50914',     // Rojo Netflix
          hover: '#f40612',
          suave: '#b20710',
        },
        texto: {
          DEFAULT: '#e5e5e5',
          secundario: '#a3a3a3',
          apagado: '#737373',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-in-out',
        'slide-up': 'slideUp 0.4s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
}
