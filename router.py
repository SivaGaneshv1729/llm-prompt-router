import json
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import CLASSIFIER_PROMPT, EXPERT_PROMPTS

# Load environment variables
load_dotenv()

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Using gemini-2.5-flash for faster, cheaper responses.
MODEL = "gemini-2.5-flash"

def classify_intent(message: str) -> dict:
    """
    Classifies the user's intent using a lightweight LLM call.
    Returns a JSON object with 'intent' and 'confidence'.
    Falls back to 'unclear' if parsing fails.
    """
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=CLASSIFIER_PROMPT,
                response_mime_type="application/json",
                temperature=0.0
            )
        )
        
        content = response.text
        result = json.loads(content)
        
        # Ensure required keys exist
        intent = result.get('intent', 'unclear')
        confidence = float(result.get('confidence', 0.0))
        
        # Validate intent label against allowed list
        valid_intents = ['code', 'data', 'writing', 'career', 'unclear']
        if intent not in valid_intents:
            intent = 'unclear'
            
        return {"intent": intent, "confidence": confidence}
        
    except (json.JSONDecodeError, Exception) as e:
        # Graceful fallback on any error (parsing, network, API limits)
        print(f"Classification error: {e}")
        return {"intent": "unclear", "confidence": 0.0}

def route_and_respond(message: str, intent_data: dict) -> str:
    """
    Routes the message to the appropriate expert persona based on intent.
    If 'unclear', asks for clarification.
    """
    intent = intent_data.get('intent', 'unclear')
    
    # Requirement: Handle unclear intent without routing to a default expert
    if intent == 'unclear':
        return "I'm not quite sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"

    # Retrieve expert prompt
    system_prompt = EXPERT_PROMPTS.get(intent)
    
    # Failsafe if intent is somehow valid but missing from prompts (shouldn't happen)
    if not system_prompt:
        return "I'm not quite sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"

    # Generate response from the expert
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.7 
            )
        )
        return response.text
    except Exception as e:
        return f"Sorry, I encountered an error while consulting the {intent} expert: {e}"

def log_request(log_file: str, message: str, intent_data: dict, final_response: str):
    """
    Appends the request details to a JSON Lines log file.
    """
    log_entry = {
        "intent": intent_data.get('intent', 'unclear'),
        "confidence": intent_data.get('confidence', 0.0),
        "user_message": message,
        "final_response": final_response
    }
    
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry) + '\n')
