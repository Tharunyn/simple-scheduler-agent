import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import Agent
from config import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

agent: Agent | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    settings = get_settings()
    agent = Agent(settings)
    logger.info("Agent initialized with model: %s", settings.openrouter_model)
    yield
    logger.info("Shutting down")


app = FastAPI(title="Scheduler Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    reply = agent.chat(req.message)
    return ChatResponse(reply=reply)
