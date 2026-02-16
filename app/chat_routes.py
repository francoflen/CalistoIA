"""
Endpoints para chat conversacional con IA
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from .auth import get_current_active_user
from .gemini_ai import GeminiAI
from .interviews import InterviewManager

# Crear router
router = APIRouter(prefix="/interviews", tags=["AI Chat"])

# ==================== MODELOS ====================

class ChatMessageRequest(BaseModel):
    """Modelo para enviar mensaje en el chat"""
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Tengo 5 años de experiencia en Python y Django, he trabajado en..."
            }
        }


class ChatMessageResponse(BaseModel):
    """Modelo para respuesta del chat"""
    success: bool
    message: str
    is_question: bool = False
    timestamp: str
    metadata: Optional[dict] = None


class ChatHistoryMessage(BaseModel):
    """Modelo para mensaje en el historial"""
    id: str
    role: str
    content: str
    timestamp: str


class ChatHistoryResponse(BaseModel):
    """Modelo para historial completo del chat"""
    success: bool
    interview_id: str
    messages: List[ChatHistoryMessage]
    total_messages: int


# ==================== ENDPOINTS ====================

@router.post("/{interview_id}/chat", response_model=ChatMessageResponse)
async def send_chat_message(
    interview_id: str,
    message_data: ChatMessageRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Enviar mensaje en el chat y recibir respuesta de IA
    
    **Flujo:**
    1. Usuario envía su respuesta
    2. Sistema guarda mensaje
    3. IA genera respuesta contextual
    4. Sistema guarda respuesta de IA
    5. Retorna respuesta al usuario
    
    **Requiere:** Entrevista en estado 'in_progress'
    """
    try:
        # Validar que el mensaje no esté vacío
        if not message_data.message.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El mensaje no puede estar vacío"
            )
        
        # Generar respuesta de IA
        ai_response = await GeminiAI.generate_response(
            interview_id=interview_id,
            user_message=message_data.message,
            user_id=current_user["id"]
        )
        
        if not ai_response["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ai_response.get("error", "Error al generar respuesta")
            )
        
        return ChatMessageResponse(
            success=True,
            message=ai_response["message"],
            is_question=ai_response.get("is_question", False),
            timestamp=datetime.now().isoformat(),
            metadata=ai_response.get("metadata")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en el chat: {str(e)}"
        )


@router.get("/{interview_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener historial completo de mensajes de una entrevista
    
    Retorna todos los mensajes intercambiados entre el usuario y la IA,
    ordenados cronológicamente.
    """
    try:
        # Obtener mensajes
        messages = await InterviewManager.get_interview_messages(
            interview_id=interview_id,
            user_id=current_user["id"]
        )
        
        # Formatear mensajes
        formatted_messages = [
            ChatHistoryMessage(
                id=msg["id"],
                role=msg["role"],
                content=msg["content"],
                timestamp=msg["timestamp"]
            )
            for msg in messages
        ]
        
        return ChatHistoryResponse(
            success=True,
            interview_id=interview_id,
            messages=formatted_messages,
            total_messages=len(formatted_messages)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener historial: {str(e)}"
        )


@router.post("/{interview_id}/generate-question")
async def generate_question(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Forzar generación de siguiente pregunta
    
    Útil cuando se necesita continuar la entrevista o cambiar de tema.
    """
    try:
        result = await GeminiAI.generate_first_question(
            interview_id=interview_id,
            user_id=current_user["id"]
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al generar pregunta"
            )
        
        return {
            "success": True,
            "question": result["question"],
            "question_number": result["question_number"],
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al generar pregunta: {str(e)}"
        )