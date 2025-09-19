// frontend/src/pages/AnalyseReport.jsx

import React, { useState, useContext, useEffect, useRef } from "react";
import axios from "axios";
import { AppContext } from "../context/AppContext";

const AIHealthAnalyzer = () => {
  const [file, setFile] = useState(null);
  const [fileName, setFileName] = useState("");
  const [query, setQuery] = useState("");
  // --- STATE CHANGE: From single response to an array of messages ---
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  
  const { backendUrl, token } = useContext(AppContext); // <-- Get token from context
  const chatEndRef = useRef(null); // Ref to scroll to the bottom of chat

  // Scroll to the latest message whenever messages array updates
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setFileName(selectedFile.name);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file && !query) return alert("Please upload a file or enter a query");
    if (!token) return alert("You must be logged in to use the analyzer.");

    if (!backendUrl) {
      console.error("Backend URL is not configured in AppContext.");
      setMessages(prev => [...prev, { sender: 'ai', text: "Configuration error: Cannot reach the analysis service." }]);
      return;
    }

    setLoading(true);

    // Add user's query to the chat UI immediately
    const userMessageText = query || `(Uploaded File: ${fileName})`;
    const userMessage = { sender: 'user', text: userMessageText };
    setMessages(prev => [...prev, userMessage]);

    const formData = new FormData();
    if (file) formData.append("file", file);
    if (query) formData.append("query", query);
    
    // Clear inputs after preparing the form data
    setQuery(""); 
    setFile(null);
    setFileName("");

    const apiUrl = `${backendUrl}/api/analyze`;

    try {
      // --- IMPORTANT: Send Authorization header with the token ---
      const res = await axios.post(apiUrl, formData, {
        headers: {
            'Authorization': `Bearer ${token}`
        }
      });
      
      const aiMessage = { sender: 'ai', text: res.data.response };
      setMessages(prev => [...prev, aiMessage]);

    } catch (error) {
      console.error("Analysis API Error:", error.response || error.message || error);
      let errorText = "An error occurred while getting a response.";
      if (error.response) {
        errorText = `Error: ${error.response.data?.message || error.response.statusText} (Status: ${error.response.status})`;
      } else if (error.request) {
        errorText = "Error: Could not reach the analysis service.";
      }
      const aiErrorMessage = { sender: 'ai', text: errorText };
      setMessages(prev => [...prev, aiErrorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-4 sm:p-6 flex flex-col">
      <div className="max-w-4xl mx-auto w-full flex flex-col flex-grow bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="bg-blue-600 p-4 text-white text-center">
          <h1 className="text-2xl font-bold">AI Health Analyzer</h1>
          <p className="text-sm opacity-90">Conversational AI-Powered Health Analysis</p>
        </div>

        {/* --- MESSAGES DISPLAY AREA --- */}
        <div className="flex-grow p-6 overflow-y-auto">
            <div className="space-y-4">
            {messages.length === 0 && (
                <div className="text-center text-gray-500">
                    <p>Start the conversation by asking a health question or uploading a medical document.</p>
                </div>
            )}
            {messages.map((msg, index) => (
                <div key={index} className={`flex items-end gap-3 ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                    {msg.sender === 'ai' && <span className="text-2xl">🩺</span>}
                    <div
                        className={`max-w-lg p-3 rounded-2xl ${msg.sender === 'user' ? 'bg-blue-500 text-white rounded-br-none' : 'bg-gray-200 text-gray-800 rounded-bl-none'}`}
                    >
                        <div className="prose prose-sm max-w-none" dangerouslySetInnerHTML={{ __html: msg.text }} />
                    </div>
                </div>
            ))}
            {loading && (
                 <div className="flex items-end gap-3 justify-start">
                    <span className="text-2xl">🩺</span>
                    <div className="max-w-lg p-3 rounded-2xl bg-gray-200 text-gray-800 rounded-bl-none">
                        <div className="flex items-center space-x-2">
                            <div className="w-2 h-2 bg-gray-500 rounded-full animate-pulse delay-75"></div>
                            <div className="w-2 h-2 bg-gray-500 rounded-full animate-pulse delay-200"></div>
                            <div className="w-2 h-2 bg-gray-500 rounded-full animate-pulse delay-300"></div>
                        </div>
                    </div>
                 </div>
            )}
             <div ref={chatEndRef} />
            </div>
        </div>

        {/* --- INPUT FORM AREA --- */}
        <div className="p-4 border-t border-gray-200 bg-gray-50">
          <form onSubmit={handleSubmit} className="space-y-4">
            {/* File Upload UI */}
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center hover:border-blue-400 transition-colors cursor-pointer">
                <input type="file" id="file-upload" accept=".pdf,image/*" onChange={handleFileChange} className="hidden" />
                <label htmlFor="file-upload" className="cursor-pointer text-sm text-gray-600">
                    {fileName ? (
                        <span className="text-blue-600 font-medium">{fileName}</span>
                    ) : (
                        <span>Attach a file (optional)</span>
                    )}
                </label>
            </div>
            {/* Text Input and Submit Button */}
            <div className="flex items-center gap-4">
              <textarea
                rows="1"
                placeholder="Type your medical question here..."
                className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all resize-none"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSubmit(e); } }}
              />
              <button
                type="submit"
                className="py-3 px-5 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors flex items-center justify-center disabled:bg-blue-300"
                disabled={loading || (!file && !query)}
              >
                 Analyze
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default AIHealthAnalyzer;