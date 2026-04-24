from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import SessionLocal, Interaction
from agent import process_chat_with_tools

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ChatRequest(BaseModel):
    message: str

class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str
    date: str
    time: str
    attendees: str
    topics_discussed: str
    sentiment: str
    outcomes: str
    follow_up_actions: str

@app.post("/api/extract-chat")
async def extract_chat(request: ChatRequest):
    # Triggers the LangGraph agent
    extracted_json = process_chat_with_tools(request.message)
    return extracted_json

@app.post("/api/interactions")
async def create_interaction(interaction: InteractionCreate, db: Session = Depends(get_db)):
    # Save the final form to the database
    db_interaction = Interaction(**interaction.dict())
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return {"status": "success", "id": db_interaction.id}