import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client

# Load environment variables from .env file
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY in .env file")

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="ClaimPilot AI - FastAPI + Supabase PostgreSQL")


# Pydantic Schemas for Request Validation
class ClaimCreate(BaseModel):
    customer: str
    amount: float


class ClaimReplace(BaseModel):
    customer: str
    amount: float
    status: str
    paid: bool


class ClaimPartialUpdate(BaseModel):
    customer: Optional[str] = None
    amount: Optional[float] = None
    status: Optional[str] = None
    paid: Optional[bool] = None


# 1. GET - Read all claims from PostgreSQL
@app.get("/claims")
def get_all_claims():
    response = supabase.table("claims").select("*").order("id").execute()
    return {"total": len(response.data), "claims": response.data}


# 2. GET (Single) - Read one claim by ID
@app.get("/claims/{claim_id}")
def get_single_claim(claim_id: int):
    response = supabase.table("claims").select("*").eq("id", claim_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Claim not found")
    return response.data[0]


# 3. POST - Insert a new claim into PostgreSQL
@app.post("/claims", status_code=201)
def create_claim(claim: ClaimCreate):
    new_record = {
        "customer": claim.customer,
        "amount": claim.amount,
        "status": "pending",
        "paid": False,
    }
    response = supabase.table("claims").insert(new_record).execute()
    return {"message": "Claim saved to database", "claim": response.data[0]}


# 4. PUT - Replace the entire claim record in PostgreSQL
@app.put("/claims/{claim_id}")
def replace_claim(claim_id: int, updated_claim: ClaimReplace):
    existing = supabase.table("claims").select("id").eq("id", claim_id).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Claim not found")

    replacement_data = {
        "customer": updated_claim.customer,
        "amount": updated_claim.amount,
        "status": updated_claim.status,
        "paid": updated_claim.paid,
    }
    response = (
        supabase.table("claims")
        .update(replacement_data)
        .eq("id", claim_id)
        .execute()
    )
    return {"message": "Claim fully replaced (PUT)", "claim": response.data[0]}


# 5. PATCH - Partially update specific fields in PostgreSQL
@app.patch("/claims/{claim_id}")
def update_claim_partial(claim_id: int, patch_data: ClaimPartialUpdate):
    existing = supabase.table("claims").select("id").eq("id", claim_id).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Keep only fields that were actually sent in the request
    update_fields = patch_data.model_dump(exclude_unset=True)
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    response = (
        supabase.table("claims")
        .update(update_fields)
        .eq("id", claim_id)
        .execute()
    )
    return {"message": "Claim partially updated (PATCH)", "claim": response.data[0]}


# 6. DELETE - Remove a claim permanently from PostgreSQL
@app.delete("/claims/{claim_id}")
def delete_claim(claim_id: int):
    existing = supabase.table("claims").select("*").eq("id", claim_id).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Claim not found")

    supabase.table("claims").delete().eq("id", claim_id).execute()
    return {"message": "Claim permanently deleted", "deleted_claim": existing.data[0]}