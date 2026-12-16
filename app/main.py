
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="CloudNotes API",
    description="My first cloud-hosted microservice",
    version="1.0.0"
)

# Temporary storage for learning
notes = {}
next_id = 1

class Note(BaseModel):
    title: str
    content: str

@app.get("/")
def home():
    return {
        "message": "Welcome to CloudNotes API",
        "status": "running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/notes")
def create_note(note: Note):
    global next_id

    note_id = next_id
    notes[note_id] = note.model_dump()
    next_id += 1

    return {
        "id": note_id,
        "note": notes[note_id]
    }

@app.get("/notes")
def get_notes():
    return notes

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    if note_id not in notes:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    return notes[note_id]

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    if note_id not in notes:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    del notes[note_id]

    return {"message": "Note deleted successfully"}