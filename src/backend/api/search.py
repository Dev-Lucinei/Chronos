from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from ..services.search import search_service

print("LOADING SEARCH ROUTER")
router = APIRouter(prefix="/api/search", tags=["Search"])


class SearchResult(BaseModel):
    file: str
    path: str
    relativePath: str
    line: int
    content: str


@router.get("/", response_model=List[SearchResult])
async def search_files(q: str):
    """Search for text in files."""
    try:
        return search_service.search(q)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
