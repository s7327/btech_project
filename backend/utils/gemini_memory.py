import os
import sys
import json
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Store chat histories per session
chat_histories = {}

def get_chat_history(session_id: str):
    """Return the chat history for a session (create if missing)."""
    if session_id not in chat_histories:
        chat_histories[session_id] = InMemoryChatMessageHistory()
    return chat_histories[session_id]

def init_conversation(session_id="default"):
    """Initialize a conversation chain with memory for a session."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.7,
        google_api_key=GOOGLE_API_KEY
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an intelligent AI assistant. 

CRITICAL: Always format your response as a JSON object with this exact structure:
{{
  "summary": "Brief 1-2 sentence answer",
  "main_content": "Detailed explanation in plain text",
  "key_points": ["Point 1", "Point 2", "Point 3"],
  "next_steps": "What the user should do next (if applicable)"
}}

Rules:
- Use only plain text (no markdown formatting)
- Keep key_points as an array of strings
- Make summary concise and direct
- Ensure valid JSON format
- Do not include any text outside the JSON object"""),
        
        ("placeholder", "{history}"),
        ("human", "{input}"),
        ("system", "Please provide a helpful response in JSON format based on the conversation context above.")
    ])
    
    chain = prompt | llm | StrOutputParser()
    
    conversation = RunnableWithMessageHistory(
        chain,
        lambda sid: get_chat_history(sid),
        input_messages_key="input",
        history_messages_key="history"
    )
    return conversation

def clean_json_response(response_text):
    """Clean and extract JSON from response text."""
    # Remove any extra whitespace and newlines
    cleaned = response_text.strip()
    
    # Find JSON object boundaries
    start = cleaned.find('{')
    end = cleaned.rfind('}') + 1
    
    if start >= 0 and end > start:
        json_str = cleaned[start:end]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass
    
    # If JSON parsing fails, return structured fallback
    return {
        "summary": "Unable to parse response",
        "main_content": cleaned,
        "key_points": [],
        "next_steps": ""
    }

def process_query(conversation, query, session_id="default"):
    """Send a query to the conversation and get a response."""
    try:
        response = conversation.invoke(
            {"input": str(query)},
            config={"configurable": {"session_id": session_id}}
        )
        
        # Clean and parse the JSON response
        parsed_response = clean_json_response(response)
        
        return {
            "success": True,
            "data": parsed_response  # Use 'data' instead of 'response' to avoid confusion
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else ""
    if not query:
        print(json.dumps({"success": False, "error": "No query provided"}))
        sys.exit(1)

    session_id = "cli"
    conversation = init_conversation(session_id=session_id)
    result = process_query(conversation, query, session_id=session_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))
