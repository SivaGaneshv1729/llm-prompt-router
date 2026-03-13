import json
import os
import time
from groq import Groq
from dotenv import load_dotenv
from prompts import CLASSIFIER_PROMPT, EXPERT_PROMPTS

# Load environment variables
load_dotenv()

# Using llama-3.3-70b-versatile for high performance on Groq
MODEL = "llama-3.3-70b-versatile"

_client = None

def get_client():
    """Lazy initialize the Groq client."""
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            # We raise here or handle it. Raising will be caught by the functions.
            raise ValueError("GROQ_API_KEY environment variable is not set.")
        _client = Groq(api_key=api_key)
    return _client

def classify_intent(message: str, retries=3) -> dict:
    """
    Classifies the user's intent using a lightweight LLM call.
    Returns a JSON object with 'intent' and 'confidence'.
    Falls back to 'unclear' if parsing fails or retries are exhausted.
    """
    for attempt in range(retries):
        try:
            client = get_client()
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": CLASSIFIER_PROMPT
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                model=MODEL,
                # Note: Groq supports json_object if supported by the model
                response_format={"type": "json_object"},
                temperature=0.0
            )
            
            content = chat_completion.choices[0].message.content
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
            if '429' in str(e) or 'rate_limit' in str(e).lower():
                wait_time = (attempt + 1) * 5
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
            client = get_client()
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                model=MODEL,
                temperature=0.7 
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            if '429' in str(e) or 'rate_limit' in str(e).lower():
                wait_time = (attempt + 1) * 5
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
