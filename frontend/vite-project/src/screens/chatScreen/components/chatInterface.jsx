import { useState, useRef, useEffect } from "react";
import apiService from "../../../services/apiService";

const ChatInterface = ({ selectedLLM, uploadedPDFs }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [hasStartedChat, setHasStartedChat] = useState(false);
  const [connectionError, setConnectionError] = useState(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Sample initial message based on selected LLM
  // Update the welcome message useEffect in chatInterface.jsx
  useEffect(() => {
    const welcomeMessage = {
      id: Date.now(),
      type: "ai",
      content:
        selectedLLM === "company"
          ? "Hello! I'm your Company LLM assistant. I can answer questions from my knowledge base. Upload PDF documents for more specific information!"
          : "Hello! I'm your Women Empowerment LLM assistant. I have knowledge about women empowerment topics. Upload relevant documents for additional context!",
      timestamp: new Date(),
      sources: [],
    };
    setMessages([welcomeMessage]);
    setHasStartedChat(false);
    setConnectionError(null);
  }, [selectedLLM]);

  // Format timestamp
  const formatTime = (timestamp) => {
    return timestamp.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessageContent = inputMessage.trim();
    setHasStartedChat(true);
    setConnectionError(null);

    // Add user message immediately
    const userMessage = {
      id: Date.now(),
      type: "user",
      content: userMessageContent,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputMessage("");
    setIsLoading(true);

    try {
      // Call the real API with LLM type
      const response = await apiService.askQuestion(
        userMessageContent,
        selectedLLM
      );

      // Add AI response
      const aiMessage = {
        id: Date.now() + 1,
        type: "ai",
        content: response.answer,
        timestamp: new Date(),
        sources: response.sources || [],
        blocked: response.blocked || false,
        llmType: response.llm_type || selectedLLM,
      };

      setMessages((prev) => [...prev, aiMessage]);
    } catch (error) {
      console.error("Chat error:", error);

      // Show error message to user
      const errorMessage = {
        id: Date.now() + 1,
        type: "ai",
        content: `❌ Sorry, I encountered an error: ${error.message}. Please make sure the backend server is running and the LLM type is valid.`,
        timestamp: new Date(),
        sources: [],
        isError: true,
      };

      setMessages((prev) => [...prev, errorMessage]);
      setConnectionError(error.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-gray-50 dark:bg-dark-800">
      {/* Chat Header */}
      <div className="bg-white dark:bg-dark-900 border-b border-gray-200 dark:border-dark-700 p-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-title-sm font-semibold text-gray-900 dark:text-white">
              {selectedLLM === "company"
                ? "BulLM.Lite"
                : "SHE Bot"}
            </h2>
            <p className="text-body-xs text-gray-500 dark:text-gray-400 mt-1">
              {uploadedPDFs.filter((pdf) => pdf.status === "success").length > 0
                ? `${
                    uploadedPDFs.filter((pdf) => pdf.status === "success")
                      .length
                  } document${
                    uploadedPDFs.filter((pdf) => pdf.status === "success")
                      .length !== 1
                      ? "s"
                      : ""
                  } available for enhanced responses`
                : "Ready to chat with pre-stored knowledge"}
            </p>
          </div>

          {/* LLM Status Indicator */}
          <div className="flex items-center space-x-2">
            <div
              className={`w-2 h-2 rounded-full ${
                connectionError ? "bg-red-500" : "bg-green-500"
              }`}
            ></div>
            <span className="text-body-xs text-gray-600 dark:text-gray-400">
              {connectionError ? "Connection Error" : "Online"}
            </span>
          </div>
        </div>
      </div>

      {/* Connection Error Banner */}
      {connectionError && (
        <div className="bg-red-50 dark:bg-red-900/20 border-b border-red-200 dark:border-red-800 p-3">
          <p className="text-body-sm text-red-800 dark:text-red-200">
            ⚠️ Backend connection error: {connectionError}. Please check if the
            FastAPI server is running on port 8000.
          </p>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${
              message.type === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`max-w-3xl ${
                message.type === "user" ? "ml-12" : "mr-12"
              }`}
            >
              {/* Message bubble */}
              <div
                className={`${
                  message.type === "user"
                    ? "chat-bubble-user"
                    : message.isError
                    ? "bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-200 rounded-2xl px-4 py-3 max-w-md mr-auto"
                    : "chat-bubble-ai"
                }`}
              >
                <p className="text-body-sm whitespace-pre-wrap">
                  {message.content}
                </p>

                {/* Blocked message warning */}
                {message.blocked && (
                  <div className="mt-2 pt-2 border-t border-red-200 dark:border-red-600">
                    <p className="text-body-xs text-red-600 dark:text-red-400">
                      🚨 This response was filtered by safety measures
                    </p>
                  </div>
                )}

                {/* Sources (for AI messages) */}
                {message.type === "ai" &&
                  message.sources &&
                  message.sources.length > 0 &&
                  !message.isError && (
                    <div className="mt-2 pt-2 border-t border-gray-200 dark:border-gray-600">
                      <p className="text-body-xs text-gray-600 dark:text-gray-400 mb-1">
                        Sources:
                      </p>
                      <div className="flex flex-wrap gap-1">
                        {message.sources.map((source, index) => (
                          <span
                            key={index}
                            className="bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded text-body-xs"
                          >
                            📄 {source}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
              </div>

              {/* Timestamp */}
              <p
                className={`text-body-xs text-gray-500 mt-1 ${
                  message.type === "user" ? "text-right" : "text-left"
                }`}
              >
                {formatTime(message.timestamp)}
              </p>
            </div>
          </div>
        ))}

        {/* Loading indicator */}
        {isLoading && (
          <div className="flex justify-start">
            <div className="max-w-3xl mr-12">
              <div className="chat-bubble-ai">
                <div className="flex items-center space-x-2">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div
                      className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                      style={{ animationDelay: "0.1s" }}
                    ></div>
                    <div
                      className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                      style={{ animationDelay: "0.2s" }}
                    ></div>
                  </div>
                  <span className="text-body-sm text-gray-600">
                    {selectedLLM === "company"
                      ? "Company LLM"
                      : "Women Empowerment LLM"}{" "}
                    is thinking...
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Auto-scroll target */}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-white dark:bg-dark-900 border-t border-gray-200 dark:border-dark-700 p-4">
        {/* PDF Enhancement Tip */}
        {!hasStartedChat && (
          <div className="mb-3 p-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
            <p className="text-body-sm text-blue-800 dark:text-blue-200">
              💡 I can answer from my knowledge base. Upload PDF documents for
              enhanced, document-specific responses!
            </p>
          </div>
        )}

        {/* Message input */}
        <div className="flex space-x-3">
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            placeholder="Ask me anything..."
            className="input-field flex-1"
            disabled={isLoading}
            onKeyPress={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                handleSendMessage();
              }
            }}
          />
          <button
            className="btn-primary px-6"
            disabled={isLoading || !inputMessage.trim()}
            onClick={handleSendMessage}
          >
            {isLoading ? "Sending..." : "Send"}
          </button>
        </div>

        {/* Input helper text */}
        <p className="text-body-xs text-gray-500 dark:text-gray-400 mt-2">
          Press Enter to send, Shift+Enter for new line • Connected to{" "}
          {selectedLLM === "company" ? "Company" : "Women Empowerment"} LLM
        </p>
      </div>
    </div>
  );
};

export default ChatInterface;
