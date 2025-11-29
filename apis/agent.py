from fastapi import APIRouter, HTTPException, Body, BackgroundTasks
from pydantic import BaseModel
from db.database import get_database
from models import ConversationSchema
from datetime import datetime
import openai
import google.generativeai as genai
import asyncio

router = APIRouter()
db = get_database()
credentials_collection = db.get_collection("credentials")
conversations_collection = db.get_collection("conversations")

class ChatRequest(BaseModel):
    prompt: str
    provider: str  # "openai" or "gemini"

async def log_conversation(prompt: str, response: str, provider: str):
    """
    Background task to log conversation to MongoDB.
    """
    try:
        conversation = ConversationSchema(
            prompt=prompt,
            response=response,
            provider=provider,
            timestamp=datetime.utcnow()
        )
        await conversations_collection.insert_one(conversation.dict())
    except Exception as e:
        print(f"Failed to log conversation: {e}")

@router.post("/chat", response_description="Chat with AI Assistant")
async def chat(background_tasks: BackgroundTasks, request: ChatRequest = Body(...)):
    provider = request.provider.lower()
    
    # Fetch credential for the provider
    credential = await credentials_collection.find_one({"service_name": provider})
    print(credential)
    if not credential or "api_key" not in credential:
        raise HTTPException(status_code=404, detail=f"API key for {provider} not found")
    
    api_key = credential["api_key"]
    print(api_key)
    response_text = ""

    try:
        if provider == "openai":
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo", 
                messages=[{"role": "user", "content": request.prompt}]
            )
            response_text = response.choices[0].message.content
        
        elif provider == "gemini":
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            response = model.generate_content(request.prompt)
            response_text = response.text
            print(response_text)
        
        else:
            raise HTTPException(status_code=400, detail="Invalid provider. Use 'openai' or 'gemini'")

        # Add logging to background tasks
        background_tasks.add_task(log_conversation, request.prompt, response_text, provider)
        
        return {"response": response_text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
