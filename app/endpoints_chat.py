"""
Endpoints para IA Conversacional - Agregar a main.py
PRÓXIMA FASE: Integración con OpenAI GPT-4o
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from auth import get_current_active_user
from conversational_ai import ConversationalAI
from interviews import InterviewManager

# Crear router para endpoints de chat
chat_router = APIRouter(prefix="/interviews", tags=["AI Chat"])

# ==================== MODELOS PYDANTIC ====================

class ChatMessageRequest(BaseModel):
    """Modelo para enviar mensaje en el chat"""
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Tengo 5 años de experiencia en Python y Django..."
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
    role: str  # 'user' o 'assistant'
    content: str
    timestamp: str


class ChatHistoryResponse(BaseModel):
    """Modelo para historial completo del chat"""
    success: bool
    interview_id: str
    messages: List[ChatHistoryMessage]
    total_messages: int


class GenerateQuestionRequest(BaseModel):
    """Modelo para generar pregunta adaptativa"""
    context: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "context": "El candidato mencionó experiencia en microservicios"
            }
        }


# ==================== ENDPOINTS ====================

@chat_router.post("/{interview_id}/chat", response_model=ChatMessageResponse)
async def send_chat_message(
    interview_id: str,
    message_data: ChatMessageRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Enviar mensaje en el chat y recibir respuesta de IA
    
    Flujo:
    1. Usuario envía su respuesta
    2. Sistema guarda mensaje
    3. IA genera respuesta contextual
    4. Sistema guarda respuesta de IA
    5. Retorna respuesta al usuario
    
    **Requiere**: Entrevista en estado 'in_progress'
    """
    try:
        # Verificar que la entrevista esté en progreso
        interview = await InterviewManager.get_interview(interview_id, current_user["id"])
        
        if interview.status != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La entrevista debe estar en estado 'in_progress'. Estado actual: {interview.status}"
            )
        
        # Generar respuesta de IA
        ai_response = await ConversationalAI.generate_response(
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


@chat_router.get("/{interview_id}/messages", response_model=ChatHistoryResponse)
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


@chat_router.post("/{interview_id}/generate-question")
async def generate_next_question(
    interview_id: str,
    request_data: GenerateQuestionRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Generar siguiente pregunta adaptativa basada en el contexto
    
    Útil cuando:
    - El candidato terminó de responder
    - Se necesita profundizar en un tema
    - Se quiere cambiar de competencia a evaluar
    
    **Nota**: La IA genera preguntas automáticamente en el flujo normal,
    pero este endpoint permite forzar la generación cuando sea necesario.
    """
    try:
        result = await ConversationalAI.generate_adaptive_question(
            interview_id=interview_id,
            user_id=current_user["id"],
            context=request_data.context
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Error al generar pregunta")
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


# ==================== CÓMO USAR ESTE CÓDIGO ====================

"""
Para integrar estos endpoints en tu main.py:

1. Asegúrate de tener instalado OpenAI:
   pip install openai

2. Agrega tu API key al archivo .env:
   OPENAI_API_KEY=sk-...

3. Crea el archivo conversational_ai.py con el código proporcionado

4. En main.py, importa y registra el router:

   from endpoints_chat import chat_router
   
   # Después de crear la app FastAPI
   app.include_router(chat_router)

5. Los endpoints estarán disponibles en:
   - POST /interviews/{id}/chat
   - GET /interviews/{id}/messages
   - POST /interviews/{id}/generate-question

6. Ejemplo de uso:

   # Iniciar entrevista
   POST /interviews/{id}/start
   
   # Enviar primer mensaje
   POST /interviews/{id}/chat
   Body: {"message": "Hola, estoy listo para comenzar"}
   
   # Recibir respuesta de IA
   Response: {
     "success": true,
     "message": "Perfecto! Comencemos con una pregunta sobre tu experiencia...",
     "is_question": true,
     "timestamp": "2025-10-01T..."
   }
   
   # Continuar conversación
   POST /interviews/{id}/chat
   Body: {"message": "Tengo 5 años de experiencia en Python..."}
   
   # Ver historial completo
   GET /interviews/{id}/messages
"""

# ==================== EJEMPLO DE FLUJO COMPLETO ====================

"""
FLUJO TÍPICO DE UNA ENTREVISTA CON IA:

1. Usuario crea entrevista:
   POST /interviews
   {
     "title": "Entrevista Backend Developer",
     "interview_type": "technical",
     "estimated_duration": 30
   }

2. Usuario inicia entrevista:
   POST /interviews/{id}/start
   {
     "message": "Listo para comenzar"
   }
   
   Response:
   {
     "id": "...",
     "status": "in_progress",
     "current_question": "¡Hola! Comencemos con una pregunta técnica. ¿Puedes contarme sobre tu experiencia con programación y qué tecnologías dominas?",
     ...
   }

3. Usuario responde:
   POST /interviews/{id}/chat
   {
     "message": "Tengo 5 años de experiencia en Python, Django y FastAPI. También trabajo con PostgreSQL y Redis..."
   }
   
   Response:
   {
     "success": true,
     "message": "Excelente experiencia con Python! Me gustaría profundizar en tu conocimiento de FastAPI. ¿Puedes describir un proyecto desafiante que hayas desarrollado con este framework?",
     "is_question": true
   }

4. Continúa la conversación...
   (Múltiples intercambios)

5. Usuario finaliza:
   POST /interviews/{id}/finish
   {
     "reason": "Entrevista completada",
     "feedback": "Buena experiencia"
   }

6. Ver historial completo:
   GET /interviews/{id}/messages
   
   Response:
   {
     "success": true,
     "messages": [
       {
         "role": "assistant",
         "content": "¡Hola! Comencemos...",
         "timestamp": "..."
       },
       {
         "role": "user",
         "content": "Tengo 5 años...",
         "timestamp": "..."
       },
       ...
     ],
     "total_messages": 20
   }
"""