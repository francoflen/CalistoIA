"""
Módulo de Gestión de Candidatos - Calisto IA
Versión: 4.0
Descripción: CRUD completo para gestión de candidatos con estadísticas
"""

from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from datetime import datetime
from fastapi import HTTPException, status

from .database import DatabaseManager
from .models import (
    CandidateCreate, CandidateUpdate, Candidate, CandidateWithStats,
    CandidateStatus, ExperienceLevel
)


class CandidateManager:
    """
    Gestor de operaciones CRUD para candidatos
    """
    
    @staticmethod
    async def create_candidate(
        candidate_data: CandidateCreate,
        user_id: UUID
    ) -> Candidate:
        """
        Crear nuevo candidato
        
        Args:
            candidate_data: Datos del candidato
            user_id: ID del usuario que crea el candidato
            
        Returns:
            Candidato creado
            
        Raises:
            HTTPException: Si el email ya existe o hay error en BD
        """
        try:
            # Verificar si el email ya existe para este usuario
            existing = await DatabaseManager.select_one(
                "candidates",
                {
                    "email": candidate_data.email.lower(),
                    "created_by": str(user_id)
                }
            )
            
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe un candidato con el email {candidate_data.email}"
                )
            
            # Preparar datos para inserción
            insert_data = candidate_data.model_dump()
            insert_data["email"] = candidate_data.email.lower()
            insert_data["created_by"] = str(user_id)
            insert_data["metadata"] = {}
            
            # Insertar en BD
            result = await DatabaseManager.insert("candidates", insert_data)
            
            return Candidate(**result)
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear candidato: {str(e)}"
            )
    
    @staticmethod
    async def get_candidate(
        candidate_id: UUID,
        user_id: UUID
    ) -> Candidate:
        """
        Obtener candidato por ID
        
        Args:
            candidate_id: ID del candidato
            user_id: ID del usuario propietario
            
        Returns:
            Candidato encontrado
            
        Raises:
            HTTPException: Si no se encuentra el candidato
        """
        try:
            candidate = await DatabaseManager.select_one(
                "candidates",
                {
                    "id": str(candidate_id),
                    "created_by": str(user_id)
                }
            )
            
            if not candidate:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Candidato no encontrado"
                )
            
            return Candidate(**candidate)
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener candidato: {str(e)}"
            )
    
    @staticmethod
    async def get_candidate_with_stats(
        candidate_id: UUID,
        user_id: UUID
    ) -> CandidateWithStats:
        """
        Obtener candidato con estadísticas de entrevistas
        
        Args:
            candidate_id: ID del candidato
            user_id: ID del usuario propietario
            
        Returns:
            Candidato con estadísticas
        """
        try:
            # Obtener candidato base
            candidate = await CandidateManager.get_candidate(candidate_id, user_id)
            
            # Obtener estadísticas de entrevistas
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Contar entrevistas
            interviews_response = supabase.table("interviews")\
                .select("id, status", count="exact")\
                .eq("candidate_id", str(candidate_id))\
                .execute()
            
            total_interviews = interviews_response.count or 0
            completed = len([i for i in interviews_response.data if i.get("status") == "completed"])
            
            # Obtener promedio de scores
            evaluations_response = supabase.table("evaluations")\
                .select("global_score")\
                .in_("interview_id", [i["id"] for i in interviews_response.data])\
                .execute()
            
            scores = [e["global_score"] for e in evaluations_response.data if e.get("global_score")]
            average_score = sum(scores) / len(scores) if scores else None
            
            # Construir respuesta
            candidate_dict = candidate.model_dump()
            candidate_dict.update({
                "total_interviews": total_interviews,
                "completed_interviews": completed,
                "average_score": average_score
            })
            
            return CandidateWithStats(**candidate_dict)
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener estadísticas: {str(e)}"
            )
    
    @staticmethod
    async def list_candidates(
        user_id: UUID,
        page: int = 1,
        limit: int = 10,
        status_filter: Optional[CandidateStatus] = None,
        search: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Tuple[List[Candidate], int]:
        """
        Listar candidatos con filtros y paginación
        
        Args:
            user_id: ID del usuario
            page: Número de página
            limit: Registros por página
            status_filter: Filtrar por estado
            search: Búsqueda por nombre o email
            tags: Filtrar por tags
            
        Returns:
            Tupla (lista de candidatos, total de registros)
        """
        try:
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Construir query base
            query = supabase.table("candidates")\
                .select("*", count="exact")\
                .eq("created_by", str(user_id))
            
            # Aplicar filtros
            if status_filter:
                query = query.eq("status", status_filter.value)
            
            if search:
                # Búsqueda por nombre o email
                query = query.or_(
                    f"full_name.ilike.%{search}%,email.ilike.%{search}%"
                )
            
            if tags and len(tags) > 0:
                # Filtrar por tags (PostgreSQL array contains)
                query = query.contains("tags", tags)
            
            # Aplicar paginación
            offset = (page - 1) * limit
            query = query.order("created_at", desc=True)\
                .range(offset, offset + limit - 1)
            
            # Ejecutar query
            response = query.execute()
            
            # Convertir a modelos
            candidates = [Candidate(**item) for item in response.data]
            total = response.count or 0
            
            return candidates, total
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al listar candidatos: {str(e)}"
            )
    
    @staticmethod
    async def update_candidate(
        candidate_id: UUID,
        user_id: UUID,
        update_data: CandidateUpdate
    ) -> Candidate:
        """
        Actualizar candidato
        
        Args:
            candidate_id: ID del candidato
            user_id: ID del usuario propietario
            update_data: Datos a actualizar
            
        Returns:
            Candidato actualizado
        """
        try:
            # Verificar que existe y pertenece al usuario
            await CandidateManager.get_candidate(candidate_id, user_id)
            
            # Preparar datos de actualización
            update_dict = update_data.model_dump(exclude_unset=True)
            
            if not update_dict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No hay datos para actualizar"
                )
            
            # Si se actualiza email, normalizarlo
            if "email" in update_dict:
                update_dict["email"] = update_dict["email"].lower()
            
            # Actualizar en BD
            updated = await DatabaseManager.update(
                "candidates",
                {
                    "id": str(candidate_id),
                    "created_by": str(user_id)
                },
                update_dict
            )
            
            return Candidate(**updated)
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar candidato: {str(e)}"
            )
    
    @staticmethod
    async def delete_candidate(
        candidate_id: UUID,
        user_id: UUID
    ) -> bool:
        """
        Eliminar candidato
        
        Args:
            candidate_id: ID del candidato
            user_id: ID del usuario propietario
            
        Returns:
            True si se eliminó correctamente
            
        Raises:
            HTTPException: Si tiene entrevistas asociadas
        """
        try:
            # Verificar que existe
            await CandidateManager.get_candidate(candidate_id, user_id)
            
            # Verificar que no tenga entrevistas
            interviews_count = await DatabaseManager.count(
                "interviews",
                {"candidate_id": str(candidate_id)}
            )
            
            if interviews_count > 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"No se puede eliminar: el candidato tiene {interviews_count} entrevista(s) asociada(s)"
                )
            
            # Eliminar
            await DatabaseManager.delete(
                "candidates",
                {
                    "id": str(candidate_id),
                    "created_by": str(user_id)
                }
            )
            
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al eliminar candidato: {str(e)}"
            )
    
    @staticmethod
    async def get_candidate_interviews(
        candidate_id: UUID,
        user_id: UUID,
        page: int = 1,
        limit: int = 10
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Obtener historial de entrevistas de un candidato
        
        Args:
            candidate_id: ID del candidato
            user_id: ID del usuario
            page: Número de página
            limit: Registros por página
            
        Returns:
            Tupla (lista de entrevistas, total)
        """
        try:
            # Verificar que el candidato existe y pertenece al usuario
            await CandidateManager.get_candidate(candidate_id, user_id)
            
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Obtener entrevistas
            offset = (page - 1) * limit
            response = supabase.table("interviews")\
                .select("*", count="exact")\
                .eq("candidate_id", str(candidate_id))\
                .eq("user_id", str(user_id))\
                .order("created_at", desc=True)\
                .range(offset, offset + limit - 1)\
                .execute()
            
            return response.data, response.count or 0
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener entrevistas: {str(e)}"
            )
    
    @staticmethod
    async def get_candidates_statistics(user_id: UUID) -> Dict[str, Any]:
        """
        Obtener estadísticas generales de candidatos
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Diccionario con estadísticas
        """
        try:
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Total de candidatos
            total_response = supabase.table("candidates")\
                .select("id", count="exact")\
                .eq("created_by", str(user_id))\
                .execute()
            
            total_candidates = total_response.count or 0
            
            # Candidatos por estado
            status_response = supabase.table("candidates")\
                .select("status")\
                .eq("created_by", str(user_id))\
                .execute()
            
            status_counts = {}
            for item in status_response.data:
                status = item.get("status", "unknown")
                status_counts[status] = status_counts.get(status, 0) + 1
            
            # Candidatos con entrevistas
            interviews_response = supabase.table("interviews")\
                .select("candidate_id")\
                .eq("user_id", str(user_id))\
                .not_.is_("candidate_id", "null")\
                .execute()
            
            candidates_with_interviews = len(set(
                i["candidate_id"] for i in interviews_response.data
            ))
            
            return {
                "total_candidates": total_candidates,
                "by_status": status_counts,
                "with_interviews": candidates_with_interviews,
                "without_interviews": total_candidates - candidates_with_interviews
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener estadísticas: {str(e)}"
            )
    
    @staticmethod
    async def search_candidates(
        user_id: UUID,
        query: str,
        limit: int = 10
    ) -> List[Candidate]:
        """
        Búsqueda rápida de candidatos
        
        Args:
            user_id: ID del usuario
            query: Texto a buscar
            limit: Número máximo de resultados
            
        Returns:
            Lista de candidatos encontrados
        """
        try:
            from supabase import create_client
            import os
            
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Búsqueda por nombre, email o posición
            response = supabase.table("candidates")\
                .select("*")\
                .eq("created_by", str(user_id))\
                .or_(
                    f"full_name.ilike.%{query}%,"
                    f"email.ilike.%{query}%,"
                    f"current_position.ilike.%{query}%"
                )\
                .limit(limit)\
                .execute()
            
            return [Candidate(**item) for item in response.data]
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error en búsqueda: {str(e)}"
            )
