import os
import time
from dotenv import load_dotenv
from router import classify_intent, route_and_respond, log_request

# Ensure we have the environment loaded
load_dotenv()

LOG_FILE = "route_log.jsonl"

TEST_MESSAGES = [
    "how do i sort a list of objects in python?",
    "explain this sql query for me",
    "This paragraph sounds awkward, can you help me fix it?",
    "I'm preparing for a job interview, any tips?",
    "what's the average of these numbers: 12, 45, 23, 67, 34",
    "Help me make this better.",
    "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
    "hey",
    "Can you write me a poem about clouds?", 
    "Rewrite this sentence to be more professional.",
    "I'm not sure what to do with my career.",
    "what is a pivot table",
    "fxi thsi bug pls: for i in range(10) print(i)",
    "How do I structure a cover letter?",
    "My boss says my writing is too verbose."
]

def process_message(message: str):
    print(f"\nUser: '{message}'")
    
    # Step 1: Classify Intent
    intent_data = classify_intent(message)
    print(f"Classification: Intent='{intent_data['intent']}', Confidence={intent_data['confidence']}")
    
    # Step 2: Route and Respond
    final_response = route_and_respond(message, intent_data)
    print(f"Response:\n{final_response}")
    
    # Step 3: Log
    log_request(LOG_FILE, message, intent_data, final_response)
    print("-" * 50)

def main():
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY environment variable not set.")
        print("Please create a .env file or set it in your environment.")
        return

    print("Starting LLM-Powered Prompt Router Test Loop...")
    
    # Clear log file before test run by truncating it
    if os.path.exists(LOG_FILE):
        open(LOG_FILE, 'w').close()
        print(f"Cleared existing {LOG_FILE}")
        
    for msg in TEST_MESSAGES:
        process_message(msg)
        # Sleep generously to avoid hitting Gemini free tier global rate limits (5-15 RPM)
        time.sleep(15)
        
    print(f"\nFinished testing. Route logs saved to {LOG_FILE}")

if __name__ == "__main__":
    main()
