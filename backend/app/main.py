"""Application entry point: uvicorn app.main:app --reload"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from .database import Base, engine
from .routes import router

Base.metadata.create_all(engine)
app = FastAPI(title="Event Ticket Booking API")
app.include_router(router)


@app.exception_handler(RequestValidationError)
def readable_errors(_: Request, exc: RequestValidationError):
    message = "; ".join(f"{e['loc'][-1]}: {e['msg']}" for e in exc.errors())
    return JSONResponse({"detail": message}, status_code=422)
