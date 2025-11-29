from fastapi import APIRouter, HTTPException
from db.database import get_database
from bson.objectid import ObjectId
from typing import List

router = APIRouter()
db = get_database()
conversations_collection = db.get_collection("conversations")

def conversation_helper(conversation) -> dict:
    return {
        "id": str(conversation["_id"]),
        "prompt": conversation["prompt"],
        "response": conversation["response"],
        "provider": conversation["provider"],
        "timestamp": conversation["timestamp"],
        "metadata": conversation.get("metadata"),
    }

@router.get("/", response_description="List all conversations")
async def get_conversations():
    conversations = []
    async for conversation in conversations_collection.find().sort("timestamp", -1):
        conversations.append(conversation_helper(conversation))
    return conversations

@router.get("/{id}", response_description="Get a single conversation")
async def get_conversation(id: str):
    if (conversation := await conversations_collection.find_one({"_id": ObjectId(id)})) is not None:
        return conversation_helper(conversation)
    raise HTTPException(status_code=404, detail=f"Conversation {id} not found")

@router.delete("/{id}", response_description="Delete a conversation")
async def delete_conversation(id: str):
    delete_result = await conversations_collection.delete_one({"_id": ObjectId(id)})
    if delete_result.deleted_count == 1:
        return {"message": "Conversation deleted successfully"}
    raise HTTPException(status_code=404, detail=f"Conversation {id} not found")
