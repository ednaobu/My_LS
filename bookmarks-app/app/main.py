"""Bookmarks API: save links and list them."""
from contextlib import asynccontextmanager

from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException

from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Bookmark, create_tables, get_session


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()  # runs once when the server starts
    yield


app = FastAPI(title="Bookmarks API", lifespan=lifespan)


# --- Shapes of the data going in and out (validated automatically) ---

class BookmarkIn(BaseModel):
    url: HttpUrl
    title: str


class BookmarkOut(BaseModel):
    id: int
    url: str
    title: str

class BookmarkUpdate(BaseModel):
    title: str

# --- Routes ---

@app.get("/health")
def health():
    """A cheap endpoint that says 'I'm alive'. Docker and Kubernetes will call it."""
    return {"status": "ok"}


@app.post("/bookmarks", status_code=201, response_model=BookmarkOut)
def create_bookmark(data: BookmarkIn, db: Session = Depends(get_session)):
    bookmark = Bookmark(url=str(data.url), title=data.title)
    db.add(bookmark)
    db.commit()
    db.refresh(bookmark)  # loads the id the database assigned
    return bookmark


@app.get("/bookmarks", response_model=list[BookmarkOut])
def list_bookmarks(db: Session = Depends(get_session)):
    return db.scalars(select(Bookmark).order_by(Bookmark.id)).all()


@app.get("/bookmarks/{bookmark_id}", response_model=BookmarkOut)
def get_bookmark(bookmark_id: int, db: Session = Depends(get_session)):
    bookmark = db.get(Bookmark, bookmark_id)
    if bookmark is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    return bookmark


@app.delete("/bookmarks/{bookmark_id}", status_code=204)
def delete_bookmark(bookmark_id: int, db: Session = Depends(get_session)):
    bookmark = db.get(Bookmark, bookmark_id)
    if bookmark is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    db.delete(bookmark)
    db.commit()

@app.put("/bookmarks/{bookmark_id}", response_model=BookmarkOut)
def update_bookmark(bookmark_id: int, data: BookmarkUpdate, db: Session = Depends(get_session)):
    bookmark = db.get(Bookmark, bookmark_id)
    if bookmark is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")

    bookmark.title = data.title
    db.commit()
    db.refresh(bookmark)
    return bookmark

 # --- Website ---
# Serve the files in app/static (index.html, style.css, app.js) at "/".
# This comes last so the API routes above are matched first.
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="website")   