import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sergeyzh/rubert-mini-frida"
state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = SentenceTransformer(MODEL_NAME)
    yield
    state.clear()


app = FastAPI(lifespan=lifespan)


class EmbedRequest(BaseModel):
    text: str


class EmbedResponse(BaseModel):
    embedding: list[float]
    inference_ms: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/embed", response_model=EmbedResponse)
def embed(req: EmbedRequest):
    t0 = time.perf_counter()
    vec = state["model"].encode(req.text).tolist()
    inference_ms = (time.perf_counter() - t0) * 1000
    return {"embedding": vec, "inference_ms": inference_ms}
