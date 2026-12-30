from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config.most_used_platform import get_most_used_platforms
from model.predict import MODEL_VERSION, model, predict_output
from schema.prediction_response import PredictionResponse, build_prediction_response
from schema.user_input import Student_info
import logging

from backend.chat_service import ChatProviderError, generate_local_reply
from schema.chat import ChatRequest, ChatResponse

app = FastAPI()
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Later restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)


# Human readable
@app.get("/", include_in_schema=False)
def hello():
    return FileResponse(FRONTEND_DIR / "index.html")


# Machine readable
@app.get("/health")
def health_check():
    return {"status": "OK", "version": MODEL_VERSION, "model_loaded": model is not None}


@app.get("/metadata/platforms")
def get_platform_options():
    return {"platforms": get_most_used_platforms()}


@app.post("/predict", response_model=PredictionResponse)
def predict_addiction_score(data: Student_info):

    logger.info("Prediction request received.")

    payload = data.model_dump() if hasattr(data, "model_dump") else data.dict()

    try:
        prediction = predict_output(payload)

        logger.info(f"Prediction successful. Raw prediction: {prediction:.4f}")

        return build_prediction_response(
            raw_prediction=prediction,
            model_version=MODEL_VERSION,
        )

    except Exception as e:
        logger.exception("Prediction failed.")

        raise HTTPException(status_code=500, detail="Internal Server Error") from e


@app.post("/chat", response_model = ChatResponse)
async def chat(data: ChatRequest) -> ChatResponse:
    try:
        reply, model_name = await generate_local_reply(data)
        return ChatResponse(
            reply = reply,
            provider = "ollama",
            model = model_name,
        )
    
    except ChatProviderError as error:
        logger.warning("Local chat provider unavailable: %s", error)
        raise HTTPException(
            status_code = 503,
            detail = str(error),
        ) from error


app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")