from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import base64


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class Permission(BaseModel):
    user_email: str
    access_level: str  # "view", "edit", "admin"

class NoteCreate(BaseModel):
    title: str
    content: str
    images: List[str] = []  # Base64 encoded images
    audio: Optional[str] = None  # Base64 encoded audio
    is_public: bool = False
    permissions: List[Permission] = []

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    images: Optional[List[str]] = None
    audio: Optional[str] = None
    is_public: Optional[bool] = None
    permissions: Optional[List[Permission]] = None

class ShareRequest(BaseModel):
    user_email: str
    access_level: str

class Note(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    content: str
    images: List[str] = []
    audio: Optional[str] = None
    owner: str = "default_user"  # In real app, get from auth
    is_public: bool = False
    permissions: List[Permission] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions for MongoDB serialization
def prepare_for_mongo(data):
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    if isinstance(data.get('updated_at'), datetime):
        data['updated_at'] = data['updated_at'].isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item.get('created_at'), str):
        item['created_at'] = datetime.fromisoformat(item['created_at'])
    if isinstance(item.get('updated_at'), str):
        item['updated_at'] = datetime.fromisoformat(item['updated_at'])
    return item

# Note endpoints
@api_router.post("/notes", response_model=Note)
async def create_note(note_data: NoteCreate):
    note_dict = note_data.dict()
    note_dict['owner'] = "default_user"  # In real app, get from auth
    note_obj = Note(**note_dict)
    note_dict = prepare_for_mongo(note_obj.dict())
    
    result = await db.notes.insert_one(note_dict)
    return note_obj

@api_router.get("/notes", response_model=List[Note])
async def get_notes():
    # In real app, filter by user permissions
    notes = await db.notes.find().sort("created_at", -1).to_list(1000)  # Latest first
    parsed_notes = [parse_from_mongo(note) for note in notes]
    return [Note(**note) for note in parsed_notes]

@api_router.get("/notes/{note_id}", response_model=Note)
async def get_note(note_id: str):
    note = await db.notes.find_one({"id": note_id})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note = parse_from_mongo(note)
    return Note(**note)

@api_router.put("/notes/{note_id}", response_model=Note)
async def update_note(note_id: str, note_update: NoteUpdate):
    note = await db.notes.find_one({"id": note_id})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    update_data = {k: v for k, v in note_update.dict().items() if v is not None}
    update_data['updated_at'] = datetime.now(timezone.utc)
    
    update_data = prepare_for_mongo(update_data)
    await db.notes.update_one({"id": note_id}, {"$set": update_data})
    
    updated_note = await db.notes.find_one({"id": note_id})
    updated_note = parse_from_mongo(updated_note)
    return Note(**updated_note)

@api_router.delete("/notes/{note_id}")
async def delete_note(note_id: str):
    result = await db.notes.delete_one({"id": note_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Note deleted successfully"}

# Sharing endpoints
@api_router.post("/notes/{note_id}/share")
async def share_note(note_id: str, share_request: ShareRequest):
    note = await db.notes.find_one({"id": note_id})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Add or update permission
    permissions = note.get('permissions', [])
    
    # Remove existing permission for this user if any
    permissions = [p for p in permissions if p.get('user_email') != share_request.user_email]
    
    # Add new permission
    permissions.append({
        'user_email': share_request.user_email,
        'access_level': share_request.access_level
    })
    
    await db.notes.update_one(
        {"id": note_id},
        {"$set": {"permissions": permissions, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": f"Note shared with {share_request.user_email} with {share_request.access_level} access"}

@api_router.delete("/notes/{note_id}/share/{user_email}")
async def remove_share(note_id: str, user_email: str):
    note = await db.notes.find_one({"id": note_id})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Remove permission for this user
    permissions = note.get('permissions', [])
    permissions = [p for p in permissions if p.get('user_email') != user_email]
    
    await db.notes.update_one(
        {"id": note_id},
        {"$set": {"permissions": permissions, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": f"Access removed for {user_email}"}

@api_router.post("/notes/{note_id}/public")
async def toggle_public(note_id: str, make_public: bool):
    note = await db.notes.find_one({"id": note_id})
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    await db.notes.update_one(
        {"id": note_id},
        {"$set": {"is_public": make_public, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    status = "public" if make_public else "private"
    return {"message": f"Note is now {status}"}

# Test endpoint
@api_router.get("/")
async def root():
    return {"message": "Notes API is working"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()