from fastapi import APIRouter

from app.modules.chatbot import service
from app.modules.chatbot.schema import Answer, Question

router = APIRouter(prefix="/api/v1/chatbot", tags=["Chatbot"])


@router.post("", response_model=Answer)
def chat(data: Question):
    return service.ask(data.message)
