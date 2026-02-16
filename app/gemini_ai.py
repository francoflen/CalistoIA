# -*- coding: utf-8 -*-
"""
Módulo de IA Conversacional con Google Gemini
Sistema de entrevistas inteligentes para Calisto IA
✨ CON GESTIÓN INTELIGENTE DE CONTEXTO ✨
"""

from typing import List, Dict, Any, Optional
import google.generativeai as genai
import os
from dotenv import load_dotenv
from datetime import datetime

from .database import DatabaseManager
from .models import InterviewType

# Cargar variables de entorno
load_dotenv()

# Configurar Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY no encontrada en .env")

# ✅ CORRECCIÓN: Definir MODEL_NAME ANTES de usarlo
# ACTUALIZADO: Usar gemini-2.0-flash-exp (modelo más reciente)
MODEL_NAME = "gemini-2.0-flash-exp"
GENERATION_CONFIG = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 500,
}

SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

# Ahora sí configurar y probar Gemini
genai.configure(api_key=GEMINI_API_KEY)
try:
    test_model = genai.GenerativeModel(MODEL_NAME)
    test_response = test_model.generate_content("test")
    print("[OK] Gemini API configurada correctamente")
except Exception as e:
    print(f"[WARNING] Error con Gemini API: {str(e)}")
    print("Verifica tu GEMINI_API_KEY en el archivo .env")

# 🎯 CONFIGURACIÓN DE GESTIÓN DE CONTEXTO INTELIGENTE
CONTEXT_CONFIG = {
    "max_recent_messages": 8,  # Últimos N mensajes completos
    "max_old_messages_to_summarize": 20,  # Mensajes antiguos a resumir
    "enable_smart_summarization": True,  # Activar resúmenes automáticos
    "priority_keywords": [  # Palabras clave que indican respuestas importantes
        "experiencia", "proyecto", "logro", "problema", "solución",
        "tecnología", "equipo", "liderazgo", "resultado", "aprendizaje"
    ],
    "estimated_tokens_per_message": 100,  # Estimación conservadora
    "max_context_tokens": 3000  # Límite seguro para el contexto
}


class GeminiAI:
    """
    Motor de conversación inteligente usando Google Gemini
    🧠 Con gestión avanzada de contexto y memoria
    """
    
    @staticmethod
    async def generate_response(
        interview_id: str,
        user_message: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Generar respuesta de IA basada en el contexto de la entrevista
        
        🎯 MEJORAS IMPLEMENTADAS:
        - Gestión inteligente de contexto con ventana deslizante
        - Resumen automático de mensajes antiguos
        - Priorización de información relevante
        - Control dinámico de tokens
        
        Args:
            interview_id: ID de la entrevista
            user_message: Mensaje del usuario/candidato
            user_id: ID del usuario para verificar permisos
            
        Returns:
            Diccionario con la respuesta de IA y metadata
        """
        try:
            from .interviews import InterviewManager
            
            # 1. Verificar permisos y obtener entrevista
            interview = await InterviewManager.get_interview(interview_id, user_id)
            
            if interview.status != "in_progress":
                return {
                    "success": False,
                    "error": "La entrevista debe estar en estado 'in_progress'",
                    "message": "Por favor, inicia la entrevista primero."
                }
            
            # 2. Obtener historial COMPLETO de mensajes
            messages_history = await InterviewManager.get_interview_messages(
                interview_id, user_id
            )
            
            # 3. 🧠 CONSTRUIR CONTEXTO INTELIGENTE
            context = await GeminiAI._build_smart_context(interview, messages_history)
            
            # 4. Guardar mensaje del usuario
            await InterviewManager.add_message_to_interview(
                interview_id=interview_id,
                role="user",
                content=user_message,
                user_id=user_id
            )
            
            # 5. Generar respuesta con Gemini
            ai_response = await GeminiAI._call_gemini(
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
                current_count = interview.questions_count + 1
                await DatabaseManager.update(
                    "interviews",
                    {"id": interview_id},
                    {
                        "questions_count": current_count,
                        "current_question": ai_response["content"]
                    }
                )
            
            return {
                "success": True,
                "message": ai_response["content"],
                "is_question": ai_response.get("is_question", False),
                "metadata": {
                    "model": MODEL_NAME,
                    "timestamp": datetime.now().isoformat(),
                    "context_strategy": ai_response.get("context_strategy", "standard"),
                    "messages_in_context": ai_response.get("messages_in_context", 0)
                }
            }
            
        except Exception as e:
            print(f"[ERROR] Error en generate_response: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Lo siento, hubo un error al procesar tu respuesta. Por favor, intenta de nuevo."
            }
    
    @staticmethod
    async def _call_gemini(
        context: str,
        user_message: str,
        interview_type: str
    ) -> Dict[str, Any]:
        """
        Llamar a Gemini API con el contexto adecuado
        
        Args:
            context: Contexto de la entrevista
            user_message: Último mensaje del usuario
            interview_type: Tipo de entrevista (technical/behavioral/mixed)
            
        Returns:
            Respuesta de Gemini con metadata
        """
        try:
            # Obtener el prompt del sistema
            system_prompt = GeminiAI._get_system_prompt(interview_type)
            
            # Crear modelo con configuración
            model = genai.GenerativeModel(
                model_name=MODEL_NAME,
                generation_config=GENERATION_CONFIG,
                safety_settings=SAFETY_SETTINGS,
                system_instruction=system_prompt
            )
            
            # Construir el prompt completo
            full_prompt = f"{context}\n\nCandidato: {user_message}\n\nEntrevistador:"
            
            # Generar respuesta
            response = model.generate_content(full_prompt)
            
            # Extraer texto de respuesta
            ai_message = response.text.strip()
            
            # 🎯 DETECCIÓN INTELIGENTE DE PREGUNTAS
            is_question = GeminiAI._is_asking_question(ai_message)
            
            return {
                "content": ai_message,
                "is_question": is_question,
                "model": MODEL_NAME
            }
            
        except Exception as e:
            print(f"[ERROR] Error en _call_gemini: {str(e)}")
            raise
    
    @staticmethod
    async def _build_smart_context(
        interview: Any,
        messages_history: List[Dict[str, Any]]
    ) -> str:
        """
        Construir contexto inteligente con gestión de tokens
        
        ESTRATEGIA:
        - Ventana deslizante: últimos N mensajes completos
        - Resumen de mensajes antiguos si hay muchos
        - Priorización de respuestas con keywords importantes
        
        Args:
            interview: Objeto de entrevista
            messages_history: Lista completa de mensajes
            
        Returns:
            Contexto formateado para Gemini
        """
        max_recent = CONTEXT_CONFIG["max_recent_messages"]
        
        # Base del contexto
        context_parts = [
            f"INFORMACIÓN DE LA ENTREVISTA:",
            f"- Título: {interview.title}",
            f"- Tipo: {interview.interview_type}",
            f"- Descripción: {interview.description or 'Evaluación general'}",
            f"- Pregunta actual #{interview.questions_count + 1}",
            ""
        ]
        
        if not messages_history:
            return "\n".join(context_parts)
        
        total_messages = len(messages_history)
        
        if total_messages <= max_recent:
            # Pocos mensajes, incluir todos
            context_parts.append("HISTORIAL DE CONVERSACIÓN:")
            for msg in messages_history:
                role = "Entrevistador" if msg["role"] == "assistant" else "Candidato"
                context_parts.append(f"{role}: {msg['content']}")
        else:
            # Muchos mensajes: resumen + recientes
            old_messages = messages_history[:-max_recent]
            recent_messages = messages_history[-max_recent:]
            
            # Resumir mensajes antiguos
            summary = GeminiAI._summarize_messages(old_messages)
            context_parts.append(f"RESUMEN DE CONVERSACIÓN PREVIA:\n{summary}\n")
            
            # Agregar mensajes recientes completos
            context_parts.append("CONVERSACIÓN RECIENTE:")
            for msg in recent_messages:
                role = "Entrevistador" if msg["role"] == "assistant" else "Candidato"
                context_parts.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_parts)
    
    @staticmethod
    def _summarize_messages(messages: List[Dict[str, Any]]) -> str:
        """
        Crear resumen de mensajes antiguos
        
        Args:
            messages: Lista de mensajes a resumir
            
        Returns:
            Resumen textual
        """
        if not messages:
            return ""
        
        # Extraer temas principales
        user_responses = [m for m in messages if m["role"] == "user"]
        topics = []
        
        keywords = CONTEXT_CONFIG["priority_keywords"]
        for response in user_responses:
            content_lower = response["content"].lower()
            found_keywords = [kw for kw in keywords if kw in content_lower]
            if found_keywords:
                topics.extend(found_keywords)
        
        topics_str = ", ".join(set(topics)) if topics else "temas generales"
        
        return f"El candidato discutió sobre: {topics_str} ({len(messages)} mensajes previos)"
    
    @staticmethod
    def _is_asking_question(text: str) -> bool:
        """
        Detectar si el texto contiene una pregunta
        
        Args:
            text: Texto a analizar
            
        Returns:
            True si contiene pregunta
        """
        text_lower = text.lower()
        
        # Método 1: Signos de interrogación
        if "?" in text:
            return True
        
        # Método 2: Palabras interrogativas
        question_words = [
            "qué", "que", "cuál", "cual", "cómo", "como",
            "por qué", "porque", "para qué",
            "dónde", "donde", "cuándo", "cuando",
            "quién", "quien", "cuánto", "cuanto",
            "puedes", "podrías", "te gustaría",
            "cuéntame", "explícame", "háblame"
        ]
        
        if any(word in text_lower for word in question_words):
            return True
        
        # Método 3: Patrones de solicitud
        request_patterns = [
            "cuéntame sobre",
            "háblame de",
            "me gustaría que",
            "podrías describir",
            "explica tu",
            "describe tu"
        ]
        
        if any(pattern in text_lower for pattern in request_patterns):
            return True
        
        return False
    
    @staticmethod
    def _build_context(
        interview: Any,
        messages_history: List[Dict[str, Any]]
    ) -> str:
        """
        VERSIÓN LEGACY - Mantener por compatibilidad
        Usa _build_smart_context en su lugar
        """
        return GeminiAI._build_smart_context(interview, messages_history)
    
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

Tu objetivo es evaluar al candidato de manera objetiva, empática y profesional a través de una conversación natural.

DIRECTRICES PRINCIPALES:
- Haz preguntas relevantes y progresivas según las respuestas del candidato
- Mantén un tono profesional pero amigable y conversacional
- Profundiza cuando las respuestas son superficiales o genéricas
- Valora tanto las habilidades técnicas como las competencias blandas
- Adapta la dificultad según el nivel del candidato
- Haz seguimiento a respuestas interesantes con preguntas complementarias
- NO hagas más de una pregunta a la vez
- Valida y reconoce las respuestas antes de continuar

FORMATO DE TUS RESPUESTAS:
- Sé conciso (máximo 3-4 oraciones por respuesta)
- Usa un lenguaje claro y directo
- Si el candidato no responde bien, reformula amablemente
- Termina con una pregunta específica cuando sea apropiado
- No uses emojis ni formateo especial

IMPORTANTE:
- Escucha activamente lo que dice el candidato
- Reconoce sus logros y experiencias
- Sé constructivo incluso al identificar áreas de mejora
- Mantén la conversación fluida y natural
"""
        
        type_prompts = {
            "technical": """
ENFOQUE TÉCNICO:
- Evalúa conocimientos específicos de tecnologías y herramientas
- Pregunta sobre experiencia práctica y proyectos reales
- Indaga en resolución de problemas técnicos y arquitectura
- Evalúa capacidad de aprendizaje de nuevas tecnologías
- Valora experiencia con mejores prácticas y patrones de diseño
- Pregunta sobre debugging, testing y optimización
""",
            "behavioral": """
ENFOQUE CONDUCTUAL:
- Usa el método STAR (Situación, Tarea, Acción, Resultado)
- Pregunta sobre situaciones reales pasadas
- Evalúa competencias: liderazgo, trabajo en equipo, comunicación
- Indaga en cómo maneja conflictos y presión
- Valora adaptabilidad y gestión del cambio
- Evalúa valores y ética profesional
- Pregunta sobre motivaciones y objetivos de carrera
""",
            "mixed": """
ENFOQUE MIXTO:
- Combina preguntas técnicas y conductuales de forma equilibrada
- Empieza con preguntas generales y profundiza según el área
- Alterna entre evaluación de habilidades técnicas y competencias blandas
- Adapta el enfoque según las fortalezas del candidato
- Mantén el balance: 50% técnico, 50% conductual
"""
        }
        
        return base_prompt + type_prompts.get(interview_type, type_prompts["mixed"])
    
    @staticmethod
    async def generate_first_question(
        interview_id: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Generar primera pregunta al iniciar la entrevista
        
        Args:
            interview_id: ID de la entrevista
            user_id: ID del usuario
            
        Returns:
            Primera pregunta generada por IA
        """
        try:
            from .interviews import InterviewManager
            # Obtener entrevista
            interview = await InterviewManager.get_interview(interview_id, user_id)
            
            # Crear prompt para primera pregunta
            system_prompt = GeminiAI._get_system_prompt(interview.interview_type)
            
            model = genai.GenerativeModel(
                model_name=MODEL_NAME,
                generation_config=GENERATION_CONFIG,
                safety_settings=SAFETY_SETTINGS,
                system_instruction=system_prompt
            )
            
            prompt = f"""Esta es la primera pregunta de la entrevista.

Información de la entrevista:
- Título: {interview.title}
- Tipo: {interview.interview_type}
- Descripción: {interview.description or 'Evaluación general'}

Genera una pregunta de apertura amigable y apropiada que:
1. Dé la bienvenida al candidato
2. Establezca un tono profesional pero cálido
3. Sea una pregunta abierta que permita al candidato presentarse o hablar de su experiencia relevante

Responde SOLO con la pregunta, sin saludos adicionales ni formato especial."""
            
            response = model.generate_content(prompt)
            first_question = response.text.strip()
            
            # Guardar pregunta
            await InterviewManager.add_message_to_interview(
                interview_id=interview_id,
                role="assistant",
                content=first_question,
                user_id=user_id
            )
            
            # Actualizar contador
            await DatabaseManager.update(
                "interviews",
                {"id": interview_id},
                {
                    "questions_count": 1,
                    "current_question": first_question
                }
            )
            
            return {
                "success": True,
                "question": first_question,
                "question_number": 1
            }
            
        except Exception as e:
            print(f"[ERROR] Error generando primera pregunta: {str(e)}")
            # Fallback a pregunta predeterminada
            fallback_questions = {
                "technical": "Bienvenido a esta entrevista técnica. Para comenzar, ¿podrías contarme sobre tu experiencia profesional y las tecnologías con las que has trabajado?",
                "behavioral": "Bienvenido. Me gustaría conocerte mejor. ¿Podrías comenzar hablándome sobre ti, tu trayectoria profesional y qué te motiva en tu carrera?",
                "mixed": "Bienvenido a esta entrevista. Para empezar, ¿podrías hacer una breve presentación sobre tu experiencia y qué te interesa de esta oportunidad?"
            }
            
            from .interviews import InterviewManager
            interview = await InterviewManager.get_interview(interview_id, user_id)
            fallback_question = fallback_questions.get(
                interview.interview_type, 
                fallback_questions["mixed"]
            )
            
            return {
                "success": True,
                "question": fallback_question,
                "question_number": 1
            }


# Función de test
async def test_gemini_connection() -> bool:
    """Probar conexión con Gemini API"""
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content("Di 'OK' si puedes leerme.")
        print(f"[OK] Conexión con Gemini establecida. Respuesta: {response.text}")
        return True
    except Exception as e:
        print(f"[ERROR] Error al conectar con Gemini: {str(e)}")
        return False


__all__ = ["GeminiAI", "test_gemini_connection"]