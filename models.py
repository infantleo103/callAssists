from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class CredentialSchema(BaseModel):
    service_name: str = Field(..., example="openai")
    api_key: Optional[str] = Field(None, example="sk-...")
    username: Optional[str] = Field(None, example="user@example.com")
    password: Optional[str] = Field(None, example="secretpassword")
    metadata: Optional[Dict[str, Any]] = Field(default=None, example={"model": "gpt-4"})

    class Config:
        json_schema_extra = {
            "example": {
                "service_name": "openai",
                "api_key": "sk-...",
                "metadata": {"model": "gpt-4"}
            }
        }

class UpdateCredentialSchema(BaseModel):
    service_name: Optional[str] = Field(None, example="openai")
    api_key: Optional[str] = Field(None, example="sk-...")
    username: Optional[str] = Field(None, example="user@example.com")
    password: Optional[str] = Field(None, example="secretpassword")
    metadata: Optional[Dict[str, Any]] = Field(None, example={"model": "gpt-4"})

    class Config:
        json_schema_extra = {
            "example": {
                "service_name": "openai",
                "api_key": "new-sk-...",
                "metadata": {"model": "gpt-4-turbo"}
            }
        }

class ConversationSchema(BaseModel):
    prompt: str = Field(..., example="Hello, how are you?")
    response: str = Field(..., example="I am an AI assistant.")
    provider: str = Field(..., example="openai")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = Field(default=None)

    class Config:
        json_schema_extra = {
            "example": {
                "prompt": "Hello",
                "response": "Hi there!",
                "provider": "openai",
                "timestamp": "2023-10-27T10:00:00Z"
            }
        }
