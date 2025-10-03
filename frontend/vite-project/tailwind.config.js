/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: 'class', // Enable class-based dark mode
  theme: {
    extend: {
      animation: {
        scroll: "scroll 50s linear infinite",
        fadeIn: "fadeIn 0.5s ease-in-out",
        slideUp: "slideUp 0.3s ease-out",
      },
      keyframes: {
        scroll: {
          "0%": { transform: "translateX(0)" },
          "100%": { transform: "translateX(-50%)" },
        },
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { transform: "translateY(10px)", opacity: "0" },
          "100%": { transform: "translateY(0)", opacity: "1" },
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        heading: ["Poppins", "Inter", "sans-serif"],
        mono: ["JetBrains Mono", "Consolas", "monospace"],
      },
      colors: {
        // Perplexity-inspired primary colors
        perplexity: {
          50: "#f0f9ff",
          100: "#e0f2fe", 
          200: "#bae6fd",
          300: "#7dd3fc",
          400: "#38bdf8",
          500: "#0ea5e9", // Main Perplexity blue
          600: "#0284c7",
          700: "#0369a1",
          800: "#075985",
          900: "#0c4a6e",
        },
        
        // Dark theme colors
        dark: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
          500: "#64748b",
          600: "#475569",
          700: "#334155",
          800: "#1e293b", // Dark background
          900: "#0f172a", // Primary dark background
        },

        // Accent colors
        accent: {
          blue: "#0ea5e9",
          indigo: "#4f46e5",
          purple: "#7c3aed",
          green: "#10b981",
          yellow: "#f59e0b",
          red: "#ef4444",
        },

        // Neutral colors
        neutral: {
          light: "#ffffff",
          dark: "#0f172a",
          card: {
            light: "#ffffff",
            dark: "#1e293b",
          },
        },
      },

      boxShadow: {
        // Perplexity-style shadows
        perplexity: {
          sm: "0 1px 3px rgba(14, 165, 233, 0.1), 0 1px 2px rgba(14, 165, 233, 0.06)",
          md: "0 4px 6px rgba(14, 165, 233, 0.1), 0 2px 4px rgba(14, 165, 233, 0.06)",
          lg: "0 10px 15px rgba(14, 165, 233, 0.1), 0 4px 6px rgba(14, 165, 233, 0.05)",
          xl: "0 20px 25px rgba(14, 165, 233, 0.1), 0 10px 10px rgba(14, 165, 233, 0.04)",
        },

        dark: {
          sm: "0 1px 3px rgba(0, 0, 0, 0.5), 0 1px 2px rgba(0, 0, 0, 0.3)",
          md: "0 4px 6px rgba(0, 0, 0, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)",
          lg: "0 10px 15px rgba(0, 0, 0, 0.3), 0 4px 6px rgba(0, 0, 0, 0.1)",
          xl: "0 20px 25px rgba(0, 0, 0, 0.25), 0 10px 10px rgba(0, 0, 0, 0.1)",
        },

        glow: {
          blue: "0 0 20px rgba(14, 165, 233, 0.3)",
          purple: "0 0 20px rgba(124, 58, 237, 0.3)",
          green: "0 0 20px rgba(16, 185, 129, 0.3)",
        },
      },

      fontSize: {
        // Responsive typography
        'title-xs': [
          "clamp(1rem, calc(1rem + ((1.25 - 1) * ((100vw - 20rem) / (80 - 20)))), 1.25rem)",
          { lineHeight: "1.4", fontWeight: "600" },
        ],
        'title-sm': [
          "clamp(1.25rem, calc(1.25rem + ((1.5 - 1.25) * ((100vw - 20rem) / (80 - 20)))), 1.5rem)",
          { lineHeight: "1.3", fontWeight: "600" },
        ],
        'title-md': [
          "clamp(1.5rem, calc(1.5rem + ((2 - 1.5) * ((100vw - 20rem) / (80 - 20)))), 2rem)",
          { lineHeight: "1.2", fontWeight: "700" },
        ],
        'title-lg': [
          "clamp(2rem, calc(2rem + ((3 - 2) * ((100vw - 20rem) / (80 - 20)))), 3rem)",
          { lineHeight: "1.1", fontWeight: "700" },
        ],
        'body-xs': [
          "clamp(0.75rem, calc(0.75rem + ((0.875 - 0.75) * ((100vw - 20rem) / (80 - 20)))), 0.875rem)",
          { lineHeight: "1.5" },
        ],
        'body-sm': [
          "clamp(0.875rem, calc(0.875rem + ((1 - 0.875) * ((100vw - 20rem) / (80 - 20)))), 1rem)",
          { lineHeight: "1.6" },
        ],
        'body-md': [
          "clamp(1rem, calc(1rem + ((1.125 - 1) * ((100vw - 20rem) / (80 - 20)))), 1.125rem)",
          { lineHeight: "1.6" },
        ],
      },

      // Custom spacing for chat interface
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '100': '25rem',
        '128': '32rem',
      },

      // Custom border radius
      borderRadius: {
        'xl': '1rem',
        '2xl': '1.5rem',
        '3xl': '2rem',
      },
    },
  },
  plugins: [],
};
