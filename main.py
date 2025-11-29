from fastapi import FastAPI
from apis.credentials_api import router as credentials_router
from apis.agent import router as agent_router
from apis.conversation import router as conversation_router



from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(credentials_router, tags=["Credentials"], prefix="/credentials")
app.include_router(agent_router, tags=["AI Assistant"], prefix="/agent")
app.include_router(conversation_router, tags=["Conversations"], prefix="/conversations")



@app.get("/")
async def root():
    return {"message": "Welcome to the Credentials API"}
