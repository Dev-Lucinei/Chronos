from fastapi import APIRouter, HTTPException, Body
from typing import List
from ..services.filesystem import FileSystemService, FileNode
import os

router = APIRouter(prefix="/api/fs", tags=["FileSystem"])

# Initialize with current working directory (or project root)
# In a real IDE, this might be dynamic per workspace
WORKSPACE_ROOT = os.getcwd()
fs_service = FileSystemService(WORKSPACE_ROOT)


@router.get("/list", response_model=List[FileNode])
async def list_files(path: str = ""):
    try:
        return fs_service.list_files(path)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/content")
async def read_file(path: str):
    try:
        content = fs_service.read_file(path)
        return {"content": content}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/save")
async def save_file(path: str = Body(...), content: str = Body(...)):
    try:
        fs_service.write_file(path, content)
        return {"status": "success"}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
