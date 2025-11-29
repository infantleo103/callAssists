from motor.motor_asyncio import AsyncIOMotorClient

MONGO_DETAILS = "mongodb+srv://infantleo318:momsfold103@cluster0.iueietd.mongodb.net/call_assist?retryWrites=true&w=majority&appName=Cluster0"

client = AsyncIOMotorClient(MONGO_DETAILS)

database = client.caller_assist

def get_database():
    return database
