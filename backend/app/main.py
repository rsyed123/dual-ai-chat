from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.models.schemas import ChatRequest, ChatResponse, HealthResponse, ErrorResponse
from app.services.pipeline import run_pipeline

app = FastAPI(
    title="Dual-AI Chat API",
    description="3-stage pipeline: GPT draft → Claude critique → GPT final merge.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(status="ok")


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(
    request: ChatRequest,
    settings: Settings = Depends(get_settings),
):
    result = await run_pipeline(request.message, settings)
    return ChatResponse(
        user_message=request.message,
        gpt_draft=result["gpt_draft"],
        claude_critique=result["claude_critique"],
        final_response=result["final_response"],
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="Configuration error", detail=str(exc)).model_dump(),
    )


@app.exception_handler(RuntimeError)
async def runtime_error_handler(request: Request, exc: RuntimeError):
    return JSONResponse(
        status_code=502,
        content=ErrorResponse(error="Pipeline error", detail=str(exc)).model_dump(),
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="Internal server error", detail=str(exc)).model_dump(),
    )
