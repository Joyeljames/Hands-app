from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from supabase import create_client
import os

load_dotenv()

app = FastAPI()

# Allow React to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

supabase = create_client(
    os.environ.get("SUPABASE_URL"),
    os.environ.get("SUPABASE_SERVICE_KEY")
)

@app.get("/")
def root():
    return {"message": "Hands API is running"}

@app.get("/workers")
def get_workers():
    response = supabase.table("workers").select("*").execute()
    return response.data

@app.get("/workers/{skill}")
def get_workers_by_skill(skill: str):
    response = supabase.table("workers").select("*").eq("skill", skill).eq("is_available", True).execute()
    return response.data