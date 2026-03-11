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

def classify_intent(message: str, retries=3) -> dict:
    """
    Classifies the user's intent using a lightweight LLM call.
    Returns a JSON object with 'intent' and 'confidence'.
    Falls back to 'unclear' if parsing fails or retries are exhausted.
    """
    for attempt in range(retries):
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
            
        except Exception as e:
            if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e):
                import time
                wait_time = (attempt + 1) * 15
                print(f"Rate limit hit during classification. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"Classification error: {e}")
                return {"intent": "unclear", "confidence": 0.0}
    
    return {"intent": "unclear", "confidence": 0.0}

def route_and_respond(message: str, intent_data: dict, retries=3) -> str:
    """
    Routes the message to the appropriate expert persona based on intent.
    If 'unclear', asks for clarification.
    """
    intent = intent_data.get('intent', 'unclear')
    
    if intent == 'unclear':
        return "I'm not quite sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"

    system_prompt = EXPERT_PROMPTS.get(intent)
    
    if not system_prompt:
        return "I'm not quite sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"

    for attempt in range(retries):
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
            if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e):
                import time
                wait_time = (attempt + 1) * 15
                print(f"Rate limit hit during routing. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                return f"Sorry, I encountered an error while consulting the {intent} expert: {e}"
                
    return f"Sorry, I am currently overloaded and cannot reach the {intent} expert. Please try again later."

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
