import { useState } from "react";
import Sidebar from "./components/sideBar";
import ChatInterface from "./components/chatInterface";
import ThemeToggle from ".././../../components/shared/themeToggler";

const ChatScreen = () => {
  const [darkMode, setDarkMode] = useState(false);
  const [selectedLLM, setSelectedLLM] = useState('company') // Fix: use underscores
  const [uploadedPDFs, setUploadedPDFs] = useState([]);

  const toggleTheme = () => {
    setDarkMode(!darkMode);
    document.documentElement.classList.toggle("dark");
  };

  return (
    <div className={`min-h-screen ${darkMode ? "dark" : ""}`}>
      <div className="bg-neutral-light dark:bg-neutral-dark min-h-screen transition-colors duration-300">
        {/* Header with LLM selector and theme toggle */}
        <header className="bg-white dark:bg-dark-900 border-b border-gray-200 dark:border-dark-700 p-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-4">
              <h1 className="text-title-md text-gradient-blue font-heading">
                Multi Domain LLM
              </h1>

              {/* LLM Selector - FIXED */}
              <select
                value={selectedLLM}
                onChange={(e) => setSelectedLLM(e.target.value)}
                className="input-field"
              >
                <option value="company">BulLM.Lite</option>
                <option value="women_empowerment">
                  Women Empowerment LLM
                </option>{" "}
              </select>
            </div>

            <ThemeToggle darkMode={darkMode} toggleTheme={toggleTheme} />
          </div>
        </header>

        {/* Main content area */}
        <div className="flex h-[calc(100vh-80px)]">
          {/* Left Sidebar - PDF Upload & List */}
          <Sidebar
            uploadedPDFs={uploadedPDFs}
            setUploadedPDFs={setUploadedPDFs}
            selectedLLM={selectedLLM}
          />

          {/* Right Side - Chat Interface */}
          <ChatInterface
            selectedLLM={selectedLLM}
            uploadedPDFs={uploadedPDFs}
          />
        </div>
      </div>
    </div>
  );
};

export default ChatScreen;
