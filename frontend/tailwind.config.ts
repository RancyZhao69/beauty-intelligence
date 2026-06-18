import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        warm: {
          white: '#fffbf9',
          50: '#fef9f6',
          100: '#f8f4f1',
          200: '#f0ebe7',
          300: '#e5ddd7',
          400: '#c4b8b0',
          500: '#9e8e84',
          600: '#7a6b62',
          700: '#5c4f47',
          800: '#3d342e',
          900: '#2a2320',
          black: '#1a1614',
        },
        rose: {
          gold: '#c77dba',
          goldLight: '#d9a0cf',
          goldDark: '#a85d9a',
        },
        beauty: {
          blush: '#e8a0b4',
          blushLight: '#f2c4d4',
          blushDark: '#d07a94',
          amber: '#b8956a',
          amberLight: '#d4b48e',
          amberDark: '#9a7650',
          coral: '#e8846a',
          lavender: '#b4a0e8',
          mint: '#a0d4c8',
        },
      },
      fontFamily: {
        sans: [
          'SF Pro Display',
          'SF Pro Text',
          '-apple-system',
          'BlinkMacSystemFont',
          'PingFang SC',
          'Helvetica Neue',
          'Segoe UI',
          'sans-serif',
        ],
        display: [
          'SF Pro Display',
          '-apple-system',
          'BlinkMacSystemFont',
          'PingFang SC',
          'sans-serif',
        ],
      },
      borderRadius: {
        'apple': '18px',
        'apple-lg': '24px',
        'apple-xl': '28px',
        'pill': '980px',
      },
      spacing: {
        '18': '4.5rem',
        '22': '5.5rem',
        '26': '6.5rem',
        '30': '7.5rem',
        'section': '80px',
      },
      boxShadow: {
        'apple': '0 2px 12px rgba(0, 0, 0, 0.04)',
        'apple-md': '0 4px 24px rgba(0, 0, 0, 0.06)',
        'apple-lg': '0 8px 40px rgba(0, 0, 0, 0.08)',
        'apple-xl': '0 16px 64px rgba(0, 0, 0, 0.12)',
        'glow': '0 0 40px rgba(199, 125, 186, 0.15)',
      },
      backdropBlur: {
        'apple': '20px',
      },
      animation: {
        'fade-up': 'fadeUp 0.6s ease-out forwards',
        'scale-in': 'scaleIn 0.4s ease-out forwards',
        'slide-in': 'slideIn 0.5s ease-out forwards',
        'pulse-soft': 'pulseSoft 2s ease-in-out infinite',
      },
      keyframes: {
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        scaleIn: {
          '0%': { opacity: '0', transform: 'scale(0.95)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        },
        slideIn: {
          '0%': { opacity: '0', transform: 'translateX(-10px)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        pulseSoft: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.7' },
        },
      },
      typography: {
        DEFAULT: {
          css: {
            color: '#1a1614',
            fontFamily: 'SF Pro Text, -apple-system, PingFang SC, sans-serif',
          },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
};

export default config;
