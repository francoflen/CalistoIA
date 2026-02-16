"""
Sistema MONET - Evaluación de Competencias con IA
Analiza conversaciones de entrevistas y genera scores por competencia
VERSIÓN CORREGIDA - Modelo Gemini estable
"""

from typing import Dict, List, Any, Optional
import google.generativeai as genai
import json
from datetime import datetime
import os

from .database import supabase
from .interviews import InterviewManager


class MONETEvaluator:
    """
    Evaluador de competencias MONET usando IA
    """
    
    # ✅ CORREGIDO: Usar modelo estable igual que gemini_ai.py
    MODEL_NAME = "gemini-1.5-flash"
    
    # Definición de competencias
    COMPETENCIAS = {
        "comunicacion_oral": {
            "nombre": "Comunicación Oral",
            "descripcion": "Capacidad para expresarse clara y efectivamente",
            "keywords": ["explicar", "comunicar", "presentar", "expresar", "articular"]
        },
        "liderazgo": {
            "nombre": "Liderazgo",
            "descripcion": "Capacidad para guiar, motivar e influir en otros",
            "keywords": ["liderar", "dirigir", "motivar", "guiar", "equipo", "coordinar"]
        },
        "trabajo_equipo": {
            "nombre": "Trabajo en Equipo",
            "descripcion": "Capacidad para colaborar efectivamente con otros",
            "keywords": ["colaborar", "equipo", "conjunto", "apoyar", "cooperar"]
        },
        "resolucion_problemas": {
            "nombre": "Resolución de Problemas",
            "descripcion": "Capacidad para identificar y resolver problemas complejos",
            "keywords": ["resolver", "solucionar", "analizar", "problema", "desafío"]
        },
        "adaptabilidad": {
            "nombre": "Adaptabilidad",
            "descripcion": "Capacidad para ajustarse a cambios y nuevas situaciones",
            "keywords": ["adaptar", "flexible", "cambio", "aprender", "ajustar"]
        },
        "orientacion_cliente": {
            "nombre": "Orientación al Cliente",
            "descripcion": "Enfoque en satisfacer necesidades del cliente",
            "keywords": ["cliente", "servicio", "satisfacción", "necesidad", "atención"]
        },
        "iniciativa": {
            "nombre": "Iniciativa",
            "descripcion": "Capacidad para actuar proactivamente",
            "keywords": ["proactivo", "iniciativa", "proponer", "emprender", "adelantar"]
        },
        "responsabilidad": {
            "nombre": "Responsabilidad",
            "descripcion": "Compromiso con las tareas y resultados",
            "keywords": ["responsable", "compromiso", "cumplir", "entregar", "cargo"]
        },
        "gestion_tiempo": {
            "nombre": "Gestión del Tiempo",
            "descripcion": "Capacidad para organizar y priorizar tareas",
            "keywords": ["organizar", "priorizar", "planificar", "tiempo", "deadline"]
        },
        "creatividad": {
            "nombre": "Creatividad",
            "descripcion": "Capacidad para generar ideas innovadoras",
            "keywords": ["creativo", "innovar", "idea", "original", "diseñar"]
        },
        "tolerancia_estres": {
            "nombre": "Tolerancia al Estrés",
            "descripcion": "Capacidad para manejar presión y situaciones difíciles",
            "keywords": ["presión", "estrés", "calma", "manejar", "difícil"]
        },
        "negociacion": {
            "nombre": "Negociación",
            "descripcion": "Capacidad para llegar a acuerdos beneficiosos",
            "keywords": ["negociar", "acuerdo", "consenso", "persuadir", "convencer"]
        },
        "aprendizaje_continuo": {
            "nombre": "Aprendizaje Continuo",
            "descripcion": "Actitud de mejora y desarrollo constante",
            "keywords": ["aprender", "desarrollar", "mejorar", "capacitar", "crecer"]
        },
        "orientacion_resultados": {
            "nombre": "Orientación a Resultados",
            "descripcion": "Enfoque en lograr objetivos y metas",
            "keywords": ["resultado", "objetivo", "meta", "logro", "alcanzar"]
        },
        "integridad": {
            "nombre": "Integridad",
            "descripcion": "Honestidad y valores éticos",
            "keywords": ["ético", "honesto", "valor", "principio", "transparente"]
        }
    }
    
    @staticmethod
    async def evaluar_entrevista(
        interview_id: str,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Evaluar entrevista completa usando IA
        
        Args:
            interview_id: ID de la entrevista
            user_id: ID del usuario (para verificar permisos)
            
        Returns:
            Evaluación completa con scores por competencia
        """
        try:
            # 1. Obtener entrevista (esto verifica permisos)
            interview = await InterviewManager.get_interview(interview_id, user_id)
            
            if interview.status != "completed":
                return {
                    "success": False,
                    "error": "Solo se pueden evaluar entrevistas completadas"
                }
            
            # 2. Obtener historial de mensajes
            messages = await InterviewManager.get_interview_messages(interview_id, user_id)
            
            if len(messages) < 4:  # Mínimo 2 preguntas y 2 respuestas
                return {
                    "success": False,
                    "error": "Entrevista muy corta para evaluación (mínimo 4 mensajes)"
                }
            
            # 3. Construir contexto para IA
            conversation_text = MONETEvaluator._build_conversation_context(messages)
            
            # 4. Generar evaluación con IA
            evaluation_data = await MONETEvaluator._generate_ai_evaluation(
                conversation_text,
                interview.interview_type
            )
            
            # 5. Guardar en base de datos (SIN user_id - usa interview_id para RLS)
            evaluation_record = {
                "interview_id": interview_id,
                "global_score": evaluation_data["global_score"],
                **evaluation_data["competencias"],
                "fortalezas": json.dumps(evaluation_data["fortalezas"], ensure_ascii=False),
                "areas_mejora": json.dumps(evaluation_data["areas_mejora"], ensure_ascii=False),
                "recomendaciones": json.dumps(evaluation_data["recomendaciones"], ensure_ascii=False),
                "analisis_completo": json.dumps(evaluation_data.get("analisis_detallado", {}), ensure_ascii=False)
            }
            
            # Insertar o actualizar
            existing = supabase.table("evaluations")\
                .select("id")\
                .eq("interview_id", interview_id)\
                .execute()
            
            if existing.data:
                # Actualizar
                result = supabase.table("evaluations")\
                    .update(evaluation_record)\
                    .eq("interview_id", interview_id)\
                    .execute()
            else:
                # Insertar
                result = supabase.table("evaluations")\
                    .insert(evaluation_record)\
                    .execute()
            
            return {
                "success": True,
                "evaluation": evaluation_data,
                "evaluation_id": result.data[0]["id"] if result.data else None
            }
            
        except Exception as e:
            print(f"❌ Error en evaluar_entrevista: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def _build_conversation_context(messages: List[Dict]) -> str:
        """Construir contexto de conversación para IA"""
        context_parts = []
        for msg in messages:
            role = "Entrevistador" if msg["role"] == "assistant" else "Candidato"
            context_parts.append(f"{role}: {msg['content']}")
        
        return "\n\n".join(context_parts)
    
    @staticmethod
    async def _generate_ai_evaluation(
        conversation: str,
        interview_type: str
    ) -> Dict[str, Any]:
        """
        Generar evaluación usando IA (Gemini)
        ✅ CORREGIDO: Usa modelo estable
        """
        try:
            # Configurar Gemini
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                print("⚠️ GEMINI_API_KEY no encontrada, usando evaluación por defecto")
                return MONETEvaluator._get_default_evaluation()
            
            genai.configure(api_key=api_key)
            
            # ✅ Usar modelo estable
            model = genai.GenerativeModel(MONETEvaluator.MODEL_NAME)
            
            prompt = f"""Eres un experto en evaluación de competencias laborales usando el sistema MONET.

Analiza la siguiente conversación de entrevista y evalúa al candidato en las 15 competencias MONET.

CONVERSACIÓN:
{conversation}

TIPO DE ENTREVISTA: {interview_type}

COMPETENCIAS A EVALUAR (0-100 puntos cada una):
1. Comunicación Oral
2. Liderazgo
3. Trabajo en Equipo
4. Resolución de Problemas
5. Adaptabilidad
6. Orientación al Cliente
7. Iniciativa
8. Responsabilidad
9. Gestión del Tiempo
10. Creatividad
11. Tolerancia al Estrés
12. Negociación
13. Aprendizaje Continuo
14. Orientación a Resultados
15. Integridad

INSTRUCCIONES:
- Evalúa cada competencia con un score de 0 a 100
- Identifica 3-5 fortalezas principales
- Identifica 2-3 áreas de mejora
- Da 3-5 recomendaciones específicas
- Calcula un score global ponderado

RESPONDE ÚNICAMENTE CON UN JSON VÁLIDO CON ESTA ESTRUCTURA EXACTA:
{{
    "global_score": 85.5,
    "competencias": {{
        "comunicacion_oral": 90.0,
        "liderazgo": 75.0,
        "trabajo_equipo": 88.0,
        "resolucion_problemas": 92.0,
        "adaptabilidad": 80.0,
        "orientacion_cliente": 85.0,
        "iniciativa": 83.0,
        "responsabilidad": 90.0,
        "gestion_tiempo": 78.0,
        "creatividad": 88.0,
        "tolerancia_estres": 82.0,
        "negociacion": 76.0,
        "aprendizaje_continuo": 89.0,
        "orientacion_resultados": 91.0,
        "integridad": 95.0
    }},
    "fortalezas": [
        "Excelente capacidad de comunicación clara y estructurada",
        "Fuerte orientación a resultados y cumplimiento de objetivos",
        "Alta integridad y valores éticos bien definidos"
    ],
    "areas_mejora": [
        "Desarrollo de habilidades de liderazgo de equipos grandes",
        "Mejorar gestión del tiempo en proyectos múltiples"
    ],
    "recomendaciones": [
        "Participar en programas de liderazgo",
        "Tomar curso de gestión del tiempo",
        "Liderar proyecto piloto pequeño"
    ]
}}

IMPORTANTE: Responde SOLO con el JSON, sin texto adicional."""

            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Limpiar respuesta (remover markdown si existe)
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            elif response_text.startswith("```"):
                response_text = response_text.replace("```", "").strip()
            
            # Parsear JSON
            evaluation = json.loads(response_text)
            
            return evaluation
            
        except json.JSONDecodeError as e:
            print(f"⚠️ Error parseando JSON de IA: {str(e)}")
            print(f"Respuesta recibida: {response_text[:500] if 'response_text' in dir() else 'N/A'}")
            # Retornar evaluación por defecto
            return MONETEvaluator._get_default_evaluation()
        except Exception as e:
            print(f"❌ Error generando evaluación con IA: {str(e)}")
            import traceback
            traceback.print_exc()
            return MONETEvaluator._get_default_evaluation()
    
    @staticmethod
    def _get_default_evaluation() -> Dict[str, Any]:
        """Evaluación por defecto en caso de error"""
        return {
            "global_score": 70.0,
            "competencias": {key: 70.0 for key in MONETEvaluator.COMPETENCIAS.keys()},
            "fortalezas": [
                "Evaluación pendiente - se requiere más información",
                "Candidato completó la entrevista"
            ],
            "areas_mejora": [
                "Evaluación automática no disponible",
                "Requiere revisión manual"
            ],
            "recomendaciones": [
                "Realizar evaluación manual complementaria",
                "Solicitar información adicional si es necesario"
            ]
        }
    
    @staticmethod
    async def obtener_evaluacion(
        interview_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Obtener evaluación existente de una entrevista
        """
        try:
            # Verificar permisos (esto lanza error si el usuario no tiene acceso)
            await InterviewManager.get_interview(interview_id, user_id)
            
            response = supabase.table("evaluations")\
                .select("*")\
                .eq("interview_id", interview_id)\
                .single()\
                .execute()
            
            if not response.data:
                return None
            
            eval_data = response.data
            
            # Parsear JSONs con manejo de errores
            def safe_json_load(value, default):
                if isinstance(value, list):
                    return value
                if isinstance(value, str):
                    try:
                        return json.loads(value)
                    except:
                        return default
                return default
            
            return {
                "id": eval_data["id"],
                "interview_id": eval_data["interview_id"],
                "global_score": float(eval_data["global_score"]),
                "competencias": {
                    key: float(eval_data.get(key, 70.0)) 
                    for key in MONETEvaluator.COMPETENCIAS.keys()
                },
                "fortalezas": safe_json_load(eval_data.get("fortalezas"), []),
                "areas_mejora": safe_json_load(eval_data.get("areas_mejora"), []),
                "recomendaciones": safe_json_load(eval_data.get("recomendaciones"), []),
                "created_at": eval_data.get("created_at"),
                "updated_at": eval_data.get("updated_at")
            }
            
        except Exception as e:
            print(f"Error obteniendo evaluación: {str(e)}")
            return None