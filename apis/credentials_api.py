from fastapi import APIRouter, Body, HTTPException
from fastapi.encoders import jsonable_encoder
from models import CredentialSchema, UpdateCredentialSchema
from db.database import get_database
from bson.objectid import ObjectId
from typing import List

router = APIRouter()
db = get_database()
credentials_collection = db.get_collection("credentials")

def credential_helper(credential) -> dict:
    return {
        "id": str(credential["_id"]),
        "service_name": credential["service_name"],
        "api_key": credential.get("api_key"),
        "username": credential.get("username"),
        "password": credential.get("password"),
        "metadata": credential.get("metadata"),
    }

@router.post("/", response_description="Add new credential")
async def add_credential(credential: CredentialSchema = Body(...)):
    credential = jsonable_encoder(credential)
    new_credential = await credentials_collection.insert_one(credential)
    created_credential = await credentials_collection.find_one({"_id": new_credential.inserted_id})
    return credential_helper(created_credential)

@router.get("/", response_description="List all credentials")
async def get_credentials():
    credentials = []
    async for credential in credentials_collection.find():
        credentials.append(credential_helper(credential))
    return credentials

@router.get("/{id}", response_description="Get a single credential")
async def get_credential(id: str):
    if (credential := await credentials_collection.find_one({"_id": ObjectId(id)})) is not None:
        return credential_helper(credential)
    raise HTTPException(status_code=404, detail=f"Credential {id} not found")

@router.put("/{id}", response_description="Update a credential")
async def update_credential(id: str, req: UpdateCredentialSchema = Body(...)):
    req = {k: v for k, v in req.dict().items() if v is not None}
    if len(req) >= 1:
        update_result = await credentials_collection.update_one({"_id": ObjectId(id)}, {"$set": req})
        if update_result.modified_count == 1:
            if (updated_credential := await credentials_collection.find_one({"_id": ObjectId(id)})) is not None:
                return credential_helper(updated_credential)
    if (existing_credential := await credentials_collection.find_one({"_id": ObjectId(id)})) is not None:
        return credential_helper(existing_credential)
    raise HTTPException(status_code=404, detail=f"Credential {id} not found")

@router.delete("/{id}", response_description="Delete a credential")
async def delete_credential(id: str):
    delete_result = await credentials_collection.delete_one({"_id": ObjectId(id)})
    if delete_result.deleted_count == 1:
        return {"message": "Credential deleted successfully"}
    raise HTTPException(status_code=404, detail=f"Credential {id} not found")
