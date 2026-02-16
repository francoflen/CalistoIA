"""
Módulo de IA Conversacional para Calisto IA
Integración con OpenAI GPT-4o para entrevistas inteligentes

PRÓXIMA FASE - PLANTILLA INICIAL
"""

from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
import os
from dotenv import load_dotenv
from datetime import datetime

from database import DatabaseManager
from interviews import InterviewManager

# Cargar variables de entorno
load_dotenv()

# Cliente OpenAI
client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Configuración
MODEL = "gpt-4o"  # GPT-4o optimizado
MAX_TOKENS = 500
TEMPERATURE = 0.7


class ConversationalAI:
    """
    Motor de conversación inteligente para entrevistas
    """
    
    @staticmethod
    async def generate_response(
        interview_id: str,
        user_message: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Generar respuesta de IA basada en el contexto de la entrevista
        
        Args:
            interview_id: ID de la entrevista
            user_message: Mensaje del usuario/candidato
            user_id: ID del usuario para verificar permisos
            
        Returns:
            Diccionario con la respuesta de IA y metadata
        """
        try:
            # 1. Verificar permisos
            interview = await InterviewManager.get_interview(interview_id, user_id)
            
            # 2. Obtener historial de mensajes
            messages_history = await InterviewManager.get_interview_messages(
                interview_id, user_id
            )
            
            # 3. Construir contexto para la IA
            context = ConversationalAI._build_context(interview, messages_history)
            
            # 4. Guardar mensaje del usuario
            await InterviewManager.add_message_to_interview(
                interview_id=interview_id,
                role="user",
                content=user_message,
                user_id=user_id
            )
            
            # 5. Generar respuesta con OpenAI
            ai_response = await ConversationalAI._call_openai(
                context=context,
                user_message=user_message,
                interview_type=interview.interview_type
            )
            
            # 6. Guardar respuesta de la IA
            await InterviewManager.add_message_to_interview(
                interview_id=interview_id,
                role="assistant",
                content=ai_response["content"],
                user_id=user_id
            )
            
            # 7. Actualizar contador de preguntas si es necesario
            if ai_response.get("is_question"):
                await DatabaseManager.update(
                    "interviews",
                    {"id": interview_id},
                    {
                        "questions_count": interview.questions_count + 1,
                        "current_question": ai_response["content"]
                    }
                )
            
            return {
                "success": True,
                "message": ai_response["content"],
                "is_question": ai_response.get("is_question", False),
                "metadata": {
                    "tokens_used": ai_response.get("tokens_used"),
                    "timestamp": datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Lo siento, hubo un error al procesar tu respuesta."
            }
    
    @staticmethod
    async def _call_openai(
        context: str,
        user_message: str,
        interview_type: str
    ) -> Dict[str, Any]:
        """
        Llamar a OpenAI API con el contexto adecuado
        
        Args:
            context: Contexto de la entrevista
            user_message: Último mensaje del usuario
            interview_type: Tipo de entrevista (technical/behavioral/mixed)
            
        Returns:
            Respuesta de OpenAI con metadata
        """
        try:
            # Construir el prompt del sistema
            system_prompt = ConversationalAI._get_system_prompt(interview_type)
            
            # Preparar mensajes para OpenAI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"{context}\n\nCandidato: {user_message}"}
            ]
            
            # Llamar a OpenAI
            response = await client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )
            
            # Extraer respuesta
            ai_message = response.choices[0].message.content
            
            # Detectar si es una pregunta
            is_question = "?" in ai_message
            
            return {
                "content": ai_message,
                "is_question": is_question,
                "tokens_used": response.usage.total_tokens,
                "model": response.model
            }
            
        except Exception as e:
            print(f"Error en OpenAI API: {str(e)}")
            raise
    
    @staticmethod
    def _build_context(
        interview: Any,
        messages_history: List[Dict[str, Any]]
    ) -> str:
        """
        Construir contexto conversacional para la IA
        
        Args:
            interview: Datos de la entrevista
            messages_history: Historial de mensajes
            
        Returns:
            String con el contexto formateado
        """
        context_parts = [
            f"Entrevista: {interview.title}",
            f"Tipo: {interview.interview_type}",
            f"Descripción: {interview.description or 'N/A'}",
            "\n--- Historial de Conversación ---"
        ]
        
        # Agregar últimos N mensajes (para no exceder límite de tokens)
        recent_messages = messages_history[-10:]  # Últimos 10 mensajes
        
        for msg in recent_messages:
            role = "Entrevistador" if msg["role"] == "assistant" else "Candidato"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    @staticmethod
    def _get_system_prompt(interview_type: str) -> str:
        """
        Obtener prompt del sistema según el tipo de entrevista
        
        Args:
            interview_type: technical/behavioral/mixed
            
        Returns:
            Prompt del sistema para la IA
        """
        base_prompt = """Eres un entrevistador profesional de Calisto IA, un sistema avanzado de entrevistas con inteligencia artificial.

Tu objetivo es evaluar al candidato de manera objetiva, empática y profesional.

DIRECTRICES:
- Haz preguntas relevantes y progresivas según las respuestas
- Mantén un tono profesional pero amigable
- Profundiza cuando las respuestas son superficiales
- Valora tanto las habilidades técnicas como las competencias blandas
- Adapta la dificultad según el nivel del candidato
- Haz seguimiento a respuestas interesantes con preguntas complementarias
- No hagas más de una pregunta a la vez
- Valida las respuestas antes de continuar

FORMATO DE TUS RESPUESTAS:
- Sé conciso (máximo 3-4 oraciones)
- Usa un lenguaje claro y directo
- Si el candidato no responde bien, reformula la pregunta de otra manera
- Termina con una pregunta específica cuando sea apropiado
"""
        
        type_prompts = {
            "technical": """
ENFOQUE TÉCNICO:
- Evalúa conocimientos específicos de tecnologías
- Pregunta sobre experiencia práctica con herramientas
- Indaga en resolución de problemas técnicos
- Evalúa capacidad de aprendizaje de nuevas tecnologías
- Valora experiencia con mejores prácticas y patrones de diseño
""",
            "behavioral": """
ENFOQUE CONDUCTUAL:
- Pregunta sobre situaciones reales pasadas (método STAR)
- Evalúa competencias como liderazgo, trabajo en equipo, comunicación
- Indaga en cómo maneja conflictos y presión
- Valora adaptabilidad y gestión del cambio
- Evalúa valores y ética profesional
""",
            "mixed": """
ENFOQUE MIXTO:
- Combina preguntas técnicas y conductuales
- Empieza con preguntas generales y profundiza según sea necesario
- Alterna entre evaluación de habilidades técnicas y competencias blandas
- Adapta el enfoque según las fortalezas del candidato
"""
        }
        
        return base_prompt + type_prompts.get(interview_type, type_prompts["mixed"])
    
    @staticmethod
    async def generate_adaptive_question(
        interview_id: str,
        user_id: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generar siguiente pregunta adaptativa basada en el contexto
        
        Args:
            interview_id: ID de la entrevista
            user_id: ID del usuario
            context: Contexto adicional (opcional)
            
        Returns:
            Pregunta generada por IA
        """
        try:
            # Obtener datos de la entrevista
            interview = await InterviewManager.get_interview(interview_id, user_id)
            messages_history = await InterviewManager.get_interview_messages(
                interview_id, user_id
            )
            
            # Construir prompt para generar pregunta
            prompt = f"""Basándote en la siguiente entrevista y conversación previa, genera la SIGUIENTE pregunta más apropiada para evaluar al candidato.

Entrevista: {interview.title}
Tipo: {interview.interview_type}
Preguntas hechas hasta ahora: {interview.questions_count}

Historial reciente:
{ConversationalAI._build_context(interview, messages_history[-5:])}

{context or ''}

Genera UNA pregunta específica, relevante y que profundice en la evaluación del candidato."""
            
            response = await client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": ConversationalAI._get_system_prompt(interview.interview_type)},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.8
            )
            
            question = response.choices[0].message.content
            
            # Guardar pregunta
            await InterviewManager.add_message_to_interview(
                interview_id=interview_id,
                role="assistant",
                content=question,
                user_id=user_id
            )
            
            # Actualizar contador
            await DatabaseManager.update(
                "interviews",
                {"id": interview_id},
                {
                    "questions_count": interview.questions_count + 1,
                    "current_question": question
                }
            )
            
            return {
                "success": True,
                "question": question,
                "question_number": interview.questions_count + 1
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    async def evaluate_answer(
        user_answer: str,
        expected_competencies: List[str]
    ) -> Dict[str, Any]:
        """
        Evaluar respuesta del candidato para competencias específicas
        
        Args:
            user_answer: Respuesta del candidato
            expected_competencies: Competencias a evaluar
            
        Returns:
            Evaluación detallada de la respuesta
        """
        try:
            prompt = f"""Evalúa la siguiente respuesta del candidato en las competencias indicadas.

Respuesta: "{user_answer}"

Competencias a evaluar: {', '.join(expected_competencies)}

Proporciona:
1. Score de 0-100 para cada competencia
2. Justificación breve (1-2 líneas) para cada score
3. Fortalezas identificadas
4. Áreas de mejora

Formato de respuesta en JSON:
{{
    "competency_scores": {{"competencia": score, ...}},
    "justifications": {{"competencia": "razón", ...}},
    "strengths": ["fortaleza1", "fortaleza2"],
    "improvements": ["área1", "área2"]
}}
"""
            
            response = await client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "Eres un evaluador experto de competencias laborales."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3,  # Más determinístico para evaluación
                response_format={"type": "json_object"}
            )
            
            evaluation = response.choices[0].message.content
            
            return {
                "success": True,
                "evaluation": evaluation
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# ==================== FUNCIONES DE UTILIDAD ====================

async def test_openai_connection() -> bool:
    """Probar conexión con OpenAI API"""
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": "Test"}],
            max_tokens=5
        )
        print("✅ Conexión con OpenAI establecida correctamente")
        return True
    except Exception as e:
        print(f"❌ Error al conectar con OpenAI: {str(e)}")
        return False


# Exportar clase principal
__all__ = ["ConversationalAI", "test_openai_connection"]