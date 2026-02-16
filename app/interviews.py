from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from fastapi import HTTPException, status
from .database import supabase
from .models import (
    CreateInterviewRequest,
    InterviewResponse,
    InterviewSummary,
    InterviewStatus,
    InterviewType,
    StartInterviewRequest,
    FinishInterviewRequest
)

class InterviewManager:
    """Gestor de entrevistas con Supabase"""
    
    @staticmethod
    async def create_interview(
        user_id: str,
        interview_data: CreateInterviewRequest
    ) -> InterviewResponse:
        """Crear nueva entrevista"""
        try:
            interview_dict = {
                "user_id": user_id,
                "title": interview_data.title,
                "description": interview_data.description or "",
                "interview_type": interview_data.interview_type or "mixed",
                "estimated_duration": interview_data.estimated_duration,
                "candidate_id": str(interview_data.candidate_id) if interview_data.candidate_id else None,
                "candidate_name": interview_data.candidate_name or "Sin especificar",
                "position_applied": interview_data.position_applied or "Sin especificar",
                "status": "created",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "questions_count": 0
            }
            
            response = supabase.table("interviews").insert(interview_dict).execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="No se pudo crear la entrevista"
                )
            
            return InterviewResponse(**response.data[0])
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en create_interview: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear entrevista: {str(e)}"
            )
    
    @staticmethod
    async def get_interview(interview_id: str, user_id: str) -> InterviewResponse:
        """Obtener una entrevista específica"""
        try:
            response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada"
                )
            
            # Agregar interview_type si no existe
            if 'interview_type' not in response.data or response.data['interview_type'] is None:
                response.data['interview_type'] = 'mixed'
            
            return InterviewResponse(**response.data)
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en get_interview: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener entrevista: {str(e)}"
            )
    
    @staticmethod
    async def get_user_interviews(
        user_id: str,
        status_filter: Optional[InterviewStatus] = None,
        page: int = 1,
        limit: int = 10
    ) -> tuple[list[InterviewSummary], int]:
        """Obtener entrevistas del usuario con paginación"""
        try:
            query = supabase.table("interviews").select("*", count='exact')
            query = query.eq("user_id", user_id)
            
            if status_filter:
                query = query.eq("status", status_filter.value)
            
            offset = (page - 1) * limit
            query = query.range(offset, offset + limit - 1)
            query = query.order("created_at", desc=True)
            
            response = query.execute()
            
            # Agregar interview_type por defecto si no existe
            interviews = []
            for item in response.data:
                if 'interview_type' not in item or item['interview_type'] is None:
                    item['interview_type'] = 'mixed'
                
                try:
                    interview = InterviewSummary(**item)
                    interviews.append(interview)
                except Exception as e:
                    print(f"⚠️ Error validando entrevista {item.get('id')}: {str(e)}")
                    continue
            
            total_count = response.count if response.count else 0
            
            return interviews, total_count
            
        except Exception as e:
            print(f"❌ Error en get_user_interviews: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener entrevistas: {str(e)}"
            )
    
    @staticmethod
    async def start_interview(
        interview_id: str, 
        user_id: str, 
        start_data: StartInterviewRequest
    ) -> InterviewResponse:
        """Iniciar entrevista"""
        try:
            # Obtener entrevista
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada"
                )
            
            interview = interview_response.data
            
            # Verificar estado
            if interview["status"] != "created":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"No se puede iniciar una entrevista en estado {interview['status']}"
                )
            
            # Primera pregunta genérica
            first_question = "¡Hola! Gracias por participar en esta entrevista. Para comenzar, ¿puedes hacer una breve presentación personal?"
            
            now = datetime.now(timezone.utc)
            
            # Actualizar entrevista
            update_data = {
                "status": "in_progress",
                "started_at": now.isoformat(),
                "questions_count": 1
            }
            
            updated = supabase.table("interviews")\
                .update(update_data)\
                .eq("id", interview_id)\
                .execute()
            
            if not updated.data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="No se pudo actualizar la entrevista"
                )
            
            # Agregar interview_type si no existe
            if 'interview_type' not in updated.data[0] or updated.data[0]['interview_type'] is None:
                updated.data[0]['interview_type'] = 'mixed'
            
            return InterviewResponse(**updated.data[0])
        
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en start_interview: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al iniciar entrevista: {str(e)}"
            )
    
    @staticmethod
    async def finish_interview(
        interview_id: str, 
        user_id: str, 
        finish_data: FinishInterviewRequest
    ) -> InterviewResponse:
        """Finalizar entrevista"""
        try:
            # Obtener entrevista
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada"
                )
            
            interview = interview_response.data
            now = datetime.now(timezone.utc)
            
            # Calcular duración real
            actual_duration = None
            if interview.get("started_at"):
                started = datetime.fromisoformat(interview["started_at"].replace('Z', '+00:00'))
                duration_delta = now - started
                actual_duration = int(duration_delta.total_seconds() / 60)
            
            # Actualizar entrevista
            update_data = {
                "status": "completed",
                "completed_at": now.isoformat(),
                "actual_duration": actual_duration,
                "user_feedback": finish_data.feedback if hasattr(finish_data, 'feedback') else None
            }
            
            updated = supabase.table("interviews")\
                .update(update_data)\
                .eq("id", interview_id)\
                .execute()
            
            if not updated.data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="No se pudo finalizar la entrevista"
                )
            
            # Agregar interview_type si no existe
            if 'interview_type' not in updated.data[0] or updated.data[0]['interview_type'] is None:
                updated.data[0]['interview_type'] = 'mixed'
            
            return InterviewResponse(**updated.data[0])
        
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en finish_interview: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al finalizar entrevista: {str(e)}"
            )
    
    @staticmethod
    async def delete_interview(interview_id: str, user_id: str) -> bool:
        """Eliminar entrevista"""
        try:
            # Verificar que existe y pertenece al usuario
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada"
                )
            
            # Solo permitir eliminar si está en estado created
            if interview_response.data["status"] != "created":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Solo se pueden eliminar entrevistas que no han sido iniciadas"
                )
            
            # Eliminar
            supabase.table("interviews").delete().eq("id", interview_id).execute()
            
            return True
        
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en delete_interview: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al eliminar entrevista: {str(e)}"
            )
    
    @staticmethod
    async def get_interview_stats(user_id: str) -> Dict[str, Any]:
        """Obtener estadísticas de entrevistas del usuario"""
        try:
            # Obtener todas las entrevistas
            all_response = supabase.table("interviews")\
                .select("*")\
                .eq("user_id", user_id)\
                .execute()
            
            all_interviews = all_response.data
            total = len(all_interviews)
            
            completed = len([i for i in all_interviews if i["status"] == "completed"])
            in_progress = len([i for i in all_interviews if i["status"] == "in_progress"])
            created = len([i for i in all_interviews if i["status"] == "created"])
            
            # Duración promedio
            completed_with_duration = [i for i in all_interviews if i.get("actual_duration")]
            avg_duration = 0
            if completed_with_duration:
                avg_duration = sum(i["actual_duration"] for i in completed_with_duration) / len(completed_with_duration)
            
            return {
                "total_interviews": total,
                "completed": completed,
                "in_progress": in_progress,
                "created": created,
                "average_duration_minutes": round(avg_duration, 1),
                "completion_rate": round((completed / total * 100), 1) if total > 0 else 0
            }
        
        except Exception as e:
            print(f"❌ Error en get_interview_stats: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener estadísticas: {str(e)}"
            )
            
    @staticmethod
    async def add_message_to_interview(
        interview_id: str,
        role: str,
        content: str,
        user_id: str
    ) -> Dict[str, Any]:
        """Agregar mensaje al historial de la entrevista"""
        try:
            # Verificar que la entrevista existe y pertenece al usuario
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No tienes permisos para esta entrevista"
                )
            
            # Insertar mensaje
            message_data = {
                "interview_id": interview_id,
                "role": role,
                "content": content,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            message_response = supabase.table("interview_messages")\
                .insert(message_data)\
                .execute()
            
            if not message_response.data:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="No se pudo guardar el mensaje"
                )
            
            return message_response.data[0]
        
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en add_message_to_interview: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al agregar mensaje: {str(e)}"
            )
    
    @staticmethod
    async def get_interview_messages(
        interview_id: str,
        user_id: str
    ) -> List[Dict[str, Any]]:
        """Obtener historial de mensajes de una entrevista"""
        try:
            # Verificar permisos
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", interview_id)\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="No tienes permisos para esta entrevista"
                )
            
            # Obtener mensajes
            messages_response = supabase.table("interview_messages")\
                .select("*")\
                .eq("interview_id", interview_id)\
                .order("timestamp", desc=False)\
                .execute()
            
            return messages_response.data if messages_response.data else []
        
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ Error en get_interview_messages: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener mensajes: {str(e)}"
            )
