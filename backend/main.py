from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from supabase import create_client
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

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
    hirer_id: str
    problem: str
    matched_skill: str


@app.post("/requests/create")
def create_request(req: RequestCreate):
    logger.info(f"New request — hirer: {req.hirer_id}, problem: {req.problem}")
    
    # Check hirer exists
    existing_hirer = supabase.table("hirers").select("id").eq("id", req.hirer_id).execute()

    if not existing_hirer.data:
        logger.warning(f"Request creation failed — hirer not found: {req.hirer_id}")
        raise HTTPException(status_code=404, detail="Hirer not found")
    # Find available workers with that skill

    available_workers = supabase.table("workers").select("id, name, phone, skill ,  area, day_wage , rating").ilike("skill", req.matched_skill).eq("is_available", True).execute()
 
    if not available_workers.data:
        logger.warning(f"No available workers found for skill: {req.matched_skill}")
        raise HTTPException(status_code=404, detail="No available workers found for the requested skill")
    
    try:
        data = {
            "hirer_id": req.hirer_id,
            "problem": req.problem,
            "matched_skill": req.matched_skill,
            "status": "pending"
        }
        result = supabase.table("requests").insert(data).execute()
        logger.info(f"Request created — id: {result.data[0]['id']}, skill: {req.matched_skill}")
        return {
            "message": "Request created",
            "request": result.data[0],
            "available_workers": available_workers.data
        }
    except Exception as e:
        logger.error(f"Request creation failed — error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create request")


@app.put("/requests/{request_id}/accept")
def accept_request(request_id: str, worker_id: str):
    
    logger.info(f"Accept attempt — request: {request_id}, worker: {worker_id}")
    
    # Check request exists and is pending
    req = supabase.table("requests").select("*").eq("id", request_id).eq("status", "pending").execute()
    if not req.data:
        logger.warning(f"Accept failed — request not found or not pending: {request_id}")
        raise HTTPException(status_code=404, detail="Request not found or already handled")
    
    try:
        # Update request with worker and status
        supabase.table("requests").update({
            "worker_id": worker_id,
            "status": "accepted"
        }).eq("id", request_id).execute()
        
        # Mark worker as busy
        supabase.table("workers").update({
            "is_available": False
        }).eq("id", worker_id).execute()
        
        logger.info(f"Request accepted — request: {request_id}, worker: {worker_id}")
        return {"message": "Request accepted"}
    except Exception as e:
        logger.error(f"Accept failed — error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to accept request")


@app.put("/requests/{request_id}/decline")
def decline_request(request_id: str, worker_id: str):
    
    logger.info(f"Decline attempt — request: {request_id}, worker: {worker_id}")
    
    req = supabase.table("requests").select("*").eq("id", request_id).eq("status", "pending").execute()
    if not req.data:
        logger.warning(f"Decline failed — request not found or not pending: {request_id}")
        raise HTTPException(status_code=404, detail="Request not found or already handled")
    
    try:
        supabase.table("requests").update({
            "status": "declined"
        }).eq("id", request_id).execute()
        
        logger.info(f"Request declined — request: {request_id}")
        return {"message": "Request declined"}
    except Exception as e:
        logger.error(f"Decline failed — error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to decline request")