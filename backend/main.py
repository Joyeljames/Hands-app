from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from supabase import create_client
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
import logging

# --- Logging Setup ---

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("hands")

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
    logger.info("Fetching all workers")
    response = supabase.table("workers").select("*").execute()
    logger.info(f"Returned {len(response.data)} workers")

    return response.data

@app.get("/hirers")
def get_hirers():
    logger.info("Fetching all hirers")
    response = supabase.table("hirers").select("*").execute()
    logger.info(f"Returned {len(response.data)} hirers")
    return response.data


@app.get("/workers/{skill}")
def get_workers_by_skill(skill: str):
    logger.info(f"Searching workers — skill: {skill}")
    response = supabase.table("workers").select("*").ilike("skill", skill).eq("is_available", True).execute()
    logger.info(f"Found {len(response.data)} available {skill}s")
    return response.data

# --- Data Models ---

class WorkerRegistrater(BaseModel):

    name : str
    skill : str
    phone : str
    area : str
    day_wage : int
    latitude :Optional[float] = None
    longitude :Optional[float] = None


# --- Registration ---

@app.post("/workers/register")
def register_worker(worker: WorkerRegistrater):

     logger.info(f"Registration attempt — phone: {worker.phone}, skill: {worker.skill}")

     # Check if phone already exists
     existing_worker = supabase.table("workers").select("id").eq("phone",worker.phone).execute()
     if existing_worker.data:

            logger.warning(f"Registration failed — phone already exists: {worker.phone}")
            raise HTTPException(status_code=400, detail="Phone number already registered")

         # Check wage is reasonable
     if worker.day_wage < 100 or worker.day_wage > 10000:
            logger.warning(f"Registration failed — unreasonable wage: {worker.day_wage}")
            raise HTTPException(status_code=400, detail="Day wage must be between 100 and 10000") 


     # Insert worker

     try:
        data = worker.model_dump()
        result = supabase.table("workers").insert(data).execute()
        logger.info(f"Worker registered — id: {result.data[0]['id']}, skill: {worker.skill}, area: {worker.area}")
        return {"message": "Worker registered successfully", "worker": result.data[0]}
     except Exception as e:
        logger.error(f"Registration failed — phone: {worker.phone}, error: {str(e)}")
        raise HTTPException(status_code=500, detail="Registration failed. Try again.")


class HirerRegister(BaseModel):
    name: str
    phone: str
    area: str


@app.post("/hirers/register")
def register_hirer(hirer: HirerRegister):
     
     logger.info(f"Hirer registration — phone: {hirer.phone}, area: {hirer.area}")

     #check hirers already exists
     existing_hirer = supabase.table("hirers").select("id").eq("phone",hirer.phone).execute()
     if existing_hirer.data:
            logger.warning(f"duplicate registration blocked — phone already exists: {hirer.phone}")
            raise HTTPException(status_code=400, detail="Phone number already registered")


     try:
          data = hirer.model_dump()
          result = supabase.table("hirers").insert(data).execute()
          logger.info(f"Hirer registered — id: {result.data[0]['id']}, area: {hirer.area}")
          return {"message": "Hirer registered successfully", "hirer": result.data[0]}
     except Exception as e:
          logger.error(f"Hirer registration failed — phone: {hirer.phone}, error: {str(e)}")
          raise HTTPException(status_code=500, detail="Registration failed. Try again.")
          
          
        
    
class RequestCreate(BaseModel):
    hirer_id: UUID
    worker_id: UUID
    problem: str
    matched_skill: str




@app.post("/requests/create")
def create_request(req:RequestCreate):
     hirer = supabase.table("hirers").select("id").eq("id", str(req.hirer_id)).execute()
     if not hirer.data:
            logger.warning(f"Request creation failed — hirer not found: {req.hirer_id}")
            raise HTTPException(status_code=404, detail="Hirer not found")

     worker = supabase.table("workers").select("id").eq("id",str(req.worker_id)).eq("is_available", True).execute()
     if not worker.data:
            logger.warning(f"Request creation failed — worker not found or unavailable: {req.worker_id}")
            raise HTTPException(status_code=404, detail="Worker not found or unavailable")

     result = supabase.table("requests").insert(req.model_dump(mode="json")).execute()
     logger.info(f"Request created — id: {result.data[0]['id']}, hirer_id: {req.hirer_id}, worker_id: {req.worker_id}")
     return result.data[0]

def answer_request(request_id: UUID, worker_id: UUID, new_status: str):
    result = (
        supabase.table("requests")
        .update({"status": new_status})
        .eq("id", str(request_id))
        .eq("worker_id", str(worker_id))
        .eq("status", "pending")
        .execute()
    )
    if not result.data:
        logger.warning(f"Cannot mark {request_id} as {new_status}")
        raise HTTPException(status_code=409, detail="Not your request, or already answered")
    logger.info(f"Request {request_id} is now {new_status}")
    return result.data[0]

@app.put("/requests/{request_id}/accept")
def accept_request(request_id: UUID, worker_id: UUID):
    request = answer_request(request_id, worker_id, "accepted")
    supabase.table("workers").update({"is_available": False}).eq("id", str(worker_id)).execute()
    return request

@app.put("/requests/{request_id}/decline")
def decline_request(request_id: UUID, worker_id: UUID):
    return answer_request(request_id, worker_id, "declined")

     