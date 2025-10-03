const ThemeToggle = ({ darkMode, toggleTheme }) => {
  return (
    <button 
      onClick={toggleTheme}
      className="btn-primary glow-blue flex items-center space-x-2"
    >
      <span>{darkMode ? '☀️' : '🌙'}</span>
      <span>{darkMode ? 'Light Mode' : 'Dark Mode'}</span>
    </button>
  )
}

export default ThemeToggle
