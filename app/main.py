from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .schemas import ItemCreate, ItemUpdate, ItemOut
from . import crud

app = FastAPI(title="Microservice Lab (FastAPI + Postgres)", version="1.0.0")

# Create tables on startup (enough for lab)
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# ---- Error handling ----

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Convert default 422 to 400 (explicit lab requirement style)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "detail": "Invalid request data",
            "errors": exc.errors(),
        },
    )

@app.exception_handler(IntegrityError)
async def integrity_exception_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Database integrity error"},
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database error"},
    )

# ---- Endpoints ----

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}

@app.post("/api/v1/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_item(db, payload)
    except Exception:
        # Safety net (should not crash)
        raise HTTPException(status_code=500, detail="Unexpected server error")

@app.get("/api/v1/items", response_model=list[ItemOut])
def list_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    if skip < 0 or limit <= 0 or limit > 1000:
        raise HTTPException(status_code=400, detail="Invalid pagination params")
    return crud.list_items(db, skip=skip, limit=limit)

@app.get("/api/v1/items/{item_id}", response_model=ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.patch("/api/v1/items/{item_id}", response_model=ItemOut)
def patch_item(item_id: int, patch: ItemUpdate, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return crud.update_item(db, item, patch)

@app.delete("/api/v1/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    crud.delete_item(db, item)
    return None
