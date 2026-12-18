from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

import ai
import backend
import db


app = FastAPI(title="Project Game Master API")

EXPECTED_API_ERRORS = (
    ValueError,
    backend.AdventureNotFoundError,
    ai.KnowledgeDocumentError,
    ai.AIConfigurationError,
    ai.AIServiceError,
    db.DatabaseOperationError,
)


class CreateAdventureRequest(BaseModel):
    title: str | None = Field(default=None, max_length=80)


class SendMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.on_event("startup")
def initialize_database() -> None:
    db.initialize_database()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


def raise_api_error(error: Exception) -> None:
    if isinstance(error, ValueError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error
    if isinstance(error, backend.AdventureNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Adventure not found.",
        ) from error
    if isinstance(error, ai.KnowledgeDocumentError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    if isinstance(error, (ai.AIConfigurationError, ai.AIServiceError)):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    if isinstance(error, db.DatabaseOperationError):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed.",
        ) from error

    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Unexpected server error.",
    ) from error


@app.post("/api/adventures", status_code=status.HTTP_201_CREATED)
def create_adventure(request: CreateAdventureRequest) -> dict:
    try:
        return backend.create_adventure(request.title)
    except EXPECTED_API_ERRORS as error:
        raise_api_error(error)


@app.post("/api/adventures/{adventure_id}/messages")
def send_message(adventure_id: str, request: SendMessageRequest) -> dict:
    try:
        return backend.submit_message(adventure_id, request.message)
    except EXPECTED_API_ERRORS as error:
        raise_api_error(error)


@app.get("/api/adventures/{adventure_id}/messages")
def read_messages(adventure_id: str) -> dict:
    try:
        return backend.load_adventure(adventure_id)
    except EXPECTED_API_ERRORS as error:
        raise_api_error(error)
