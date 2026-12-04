from fastapi import APIRouter, UploadFile, File, HTTPException
from Exceptions.InvoiceExecptions import (
    UnsupportedFileTypeError,
    FileTooLargeError,
    InvalidFileError,
    InvalidContentError,
)
from .Services import AgentServices
from .Schemas import WorkerOut

router = APIRouter(prefix="/worker")

@router.post("/extrair", response_model= WorkerOut)
async def extract(file : UploadFile(...) = File(...)):
    try:
        return await AgentServices.extrair_dados(file)

    except UnsupportedFileTypeError as exc:
        raise HTTPException(status_code=415, detail=str(exc))

    except FileTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc))

    except InvalidFileError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except InvalidContentError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
