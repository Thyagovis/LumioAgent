from fastapi import APIRouter, UploadFile, File
from .Services import AgentServices
from .Schemas import WorkerOut

router = APIRouter(prefix="/worker")

@router.post("/extrair", response_model=WorkerOut)
async def extract(file: UploadFile = File(...)):
    return await AgentServices.extrair_dados(file)
