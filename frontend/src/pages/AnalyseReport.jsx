import React, { useState, useContext, useEffect } from "react";
import axios from "axios";
import { AppContext } from "../context/AppContext";

const AIHealthAnalyzer = () => {
  const [file, setFile] = useState(null);
  const [fileName, setFileName] = useState("");
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState("");
  const [summary, setSummary] = useState("");
  const [followUpQuestion, setFollowUpQuestion] = useState("");
  const [conversationHistory, setConversationHistory] = useState([]);

  // Get backendUrl from context
  const { backendUrl } = useContext(AppContext);

  // Generate a session ID when component mounts
  useEffect(() => {
    setSessionId(`session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`);
  }, []);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setFileName(selectedFile.name);
    }
  };

  const handleSummarize = async (text) => {
    try {
      const summaryResponse = await axios.post(`${backendUrl}/api/summary/summarize`, {
        text,
        sessionId
      });
      setSummary(summaryResponse.data.summary);
      setConversationHistory(prev => [...prev, { type: 'summary', content: summaryResponse.data.summary }]);
      return summaryResponse.data.summary;
    } catch (error) {
      console.error("Summary error:", error);
      throw error;
    }
  };

  const handleFollowUpQuestion = async (question) => {
    try {
      const questionResponse = await axios.post(`${backendUrl}/api/summary/question`, {
        question,
        sessionId
      });
      setConversationHistory(prev => [...prev, 
        { type: 'question', content: question },
        { type: 'answer', content: questionResponse.data.answer }
      ]);
      return questionResponse.data.answer;
    } catch (error) {
      console.error("Question error:", error);
      throw error;
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file && !query) return alert("Please upload a file or enter a query");

    // --- Check if backendUrl is available ---
    if (!backendUrl) {
        console.error("Backend URL is not configured in AppContext.");
        setResponse("Configuration error: Cannot reach the analysis service.");
        return; // Stop if URL isn't set
    }
    // --- End Check ---

    setLoading(true);
    const formData = new FormData();
    if (file) formData.append("file", file);
    if (query) formData.append("query", query);

    // --- Construct the correct API URL using backendUrl from context ---
    const apiUrl = `${backendUrl}/api/analyze`;
    console.log("Sending analysis request to:", apiUrl); // Log the URL for debugging

    try {
      // --- Use the constructed apiUrl ---
      const res = await axios.post(apiUrl, formData);
      setResponse(res.data.response);
      
      // After getting the initial analysis, generate a summary
      try {
        await handleSummarize(res.data.response);
      } catch (error) {
        console.error("Failed to generate summary:", error);
      }
    } catch (error) {
      console.error("Analysis API Error:", error.response || error.message || error); // Log detailed error
      // Provide more specific feedback if possible
      if (error.response) {
           setResponse(`Error: ${error.response.data?.message || error.response.statusText || 'Failed to get response from server.'} (Status: ${error.response.status})`);
      } else if (error.request) {
           setResponse("Error: Could not reach the analysis service. Please check your connection or the server status.");
      } else {
           setResponse("An error occurred while setting up the request.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-blue-50 to-white p-6">
      <div className="max-w-3xl mx-auto bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="bg-blue-600 p-6 text-white">
          <h1 className="text-3xl font-bold flex items-center">
            <span className="mr-2">🩺</span> AI Health Analyzer
          </h1>
          <p className="mt-2 opacity-90">
            Upload medical images or documents for AI-powered health analysis
          </p>
        </div>

        <div className="p-6">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="bg-blue-50 p-4 rounded-lg border border-blue-100">
              <p className="text-sm text-blue-800 mb-4">
                Upload a medical image (JPG/PNG) or PDF, or type a health query.
                Your input will be analyzed using the Gemini API.
              </p>

              <div className="border-2 border-dashed border-blue-200 rounded-lg p-6 text-center hover:border-blue-400 transition-colors cursor-pointer">
                <input
                  type="file"
                  id="file-upload"
                  accept=".pdf,image/*"
                  onChange={handleFileChange}
                  className="hidden"
                />
                <label htmlFor="file-upload" className="cursor-pointer">
                  <div className="flex flex-col items-center">
                    {/* SVG Icon */}
                     <svg className="w-12 h-12 text-blue-500 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path></svg>
                    {fileName ? (
                      <span className="text-blue-600 font-medium">{fileName}</span>
                    ) : (
                      <span className="text-gray-500">Drop file here or click to browse</span>
                    )}
                  </div>
                </label>
              </div>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-gray-700 font-medium mb-2">
                  Ask AI Assistant
                </label>
                <textarea
                  rows="4"
                  placeholder={response ? "Ask a follow-up question about the analysis..." : "Type your medical question here..."}
                  className="w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all"
                  value={query || followUpQuestion}
                  onChange={(e) => {
                    if (response) {
                      setFollowUpQuestion(e.target.value);
                    } else {
                      setQuery(e.target.value);
                    }
                  }}
                ></textarea>
              </div>

              <button
                onClick={async (e) => {
                  if (response && followUpQuestion) {
                    // Handle follow-up question
                    e.preventDefault();
                    setLoading(true);
                    try {
                      await handleFollowUpQuestion(followUpQuestion);
                      setFollowUpQuestion("");
                    } catch (error) {
                      console.error("Follow-up error:", error);
                    }
                    setLoading(false);
                  } else {
                    // Handle initial analysis
                    handleSubmit(e);
                  }
                }}
                type={response ? "button" : "submit"}
                className="w-full py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors flex items-center justify-center"
                disabled={loading || (!file && !query && !followUpQuestion)}
              >
                {loading ? (
                  <>
                    <svg className="animate-spin -ml-1 mr-2 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    {response ? "Processing..." : "Analyzing..."}
                  </>
                ) : (
                  <>
                    {response ? (
                      <>
                        <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-4l-4 4z"></path>
                        </svg>
                        Ask Follow-up Question
                      </>
                    ) : (
                      <>
                        <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                        </svg>
                        Analyze with AI
                      </>
                    )}
                  </>
                )}
              </button>
            </div>
          </form>

          {/* Response Area */}
          {(response || conversationHistory.length > 0) && (
            <div className="mt-8 bg-gray-50 p-6 rounded-lg border border-gray-200 shadow-inner">
              <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center">
                <svg className="w-6 h-6 text-blue-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                AI Analysis Results
              </h2>

              {/* Initial Analysis */}
              {response && (
                <div className="prose prose-blue max-w-none text-gray-700 mb-6">
                  <h3 className="text-lg font-medium text-gray-800">Initial Analysis</h3>
                  <div dangerouslySetInnerHTML={{ __html: response }} />
                </div>
              )}

              {/* Conversation History */}
              {conversationHistory.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-lg font-medium text-gray-800 mb-4">Follow-up Discussion</h3>
                  <div className="space-y-4">
                    {conversationHistory.map((item, index) => (
                      <div 
                        key={index} 
                        className={`p-3 rounded-lg ${
                          item.type === 'question' 
                            ? 'bg-blue-50 text-blue-800' 
                            : item.type === 'answer'
                            ? 'bg-gray-50 text-gray-800'
                            : 'bg-green-50 text-green-800'
                        }`}
                      >
                        <p className="text-sm font-medium mb-1">
                          {item.type === 'question' ? '❓ Question:' 
                           : item.type === 'answer' ? '💡 Answer:' 
                           : '📋 Summary:'}
                        </p>
                        <div dangerouslySetInnerHTML={{ __html: item.content }} />
                      </div>
                    ))}
                  </div>

                  {/* Follow-up Question Input */}
                  <div className="mt-6">
                    <label className="block text-gray-700 font-medium mb-2">
                      Ask a Follow-up Question
                    </label>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={followUpQuestion}
                        onChange={(e) => setFollowUpQuestion(e.target.value)}
                        placeholder="Ask about specific details..."
                        className="flex-1 p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                      />
                      <button
                        onClick={async () => {
                          if (!followUpQuestion) return;
                          setLoading(true);
                          try {
                            await handleFollowUpQuestion(followUpQuestion);
                            setFollowUpQuestion("");
                          } catch (error) {
                            console.error("Follow-up error:", error);
                          }
                          setLoading(false);
                        }}
                        disabled={loading || !followUpQuestion}
                        className="px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors disabled:bg-gray-400"
                      >
                        Ask
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer className="mt-8 text-center text-gray-500 text-sm">
        <p>This tool is for informational purposes only. Always consult with healthcare professionals.</p>
      </footer>
    </div>
  );
};

export default AIHealthAnalyzer;