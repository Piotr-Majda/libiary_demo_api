from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.api.v1.books import router as books_router
from app.core.logging import setup_logging
from app.core.config import config
from app.db.schema import Base
from app.db.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


app = FastAPI(title=config.app_name, debug=config.debug, lifespan=lifespan)
app.include_router(books_router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {"message": "Welcome to Library API. For documentation visit /docs for more information"}


@app.exception_handler(ValueError)
def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": exc.args[0]})
