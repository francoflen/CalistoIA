"""
MÃƒÂ³dulo de Magic Links para Calisto IA
Gestiona enlaces de acceso directo a entrevistas sin autenticaciÃƒÂ³n tradicional
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, List
from uuid import UUID
import secrets
import string
from fastapi import HTTPException, status

from .database import supabase
from .models import InterviewResponse


class MagicLinkManager:
    """Gestor de Magic Links para entrevistas"""
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """
        Generar token seguro y ÃƒÂºnico
        
        Args:
            length: Longitud del token (default 32)
            
        Returns:
            Token aleatorio seguro
        """
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))
    
    @staticmethod
    async def create_magic_link(
        interview_id: UUID,
        user_id: UUID,
        candidate_id: Optional[UUID] = None,
        expires_in_days: int = 7,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Crear un magic link para una entrevista
        """
        try:
            print("="*60)
            print("ðŸ” DEBUG: Iniciando create_magic_link")
            print(f"ðŸ” interview_id: {interview_id} (tipo: {type(interview_id)})")
            print(f"ðŸ” user_id: {user_id} (tipo: {type(user_id)})")
            print(f"ðŸ” candidate_id: {candidate_id}")
            print(f"ðŸ” expires_in_days: {expires_in_days}")
            print("="*60)
            
            # Verificar que la entrevista existe y pertenece al usuario
            print("ðŸ“ Paso 1: Verificando entrevista...")
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", str(interview_id))\
                .eq("user_id", str(user_id))\
                .single()\
                .execute()
            
            print(f"âœ… Entrevista encontrada: {interview_response.data is not None}")
            
            if not interview_response.data:
                print("âŒ ERROR: Entrevista no encontrada")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada o no tienes permisos"
                )
            
            # Verificar si ya existe un link activo
            print("ðŸ“ Paso 2: Verificando links existentes...")
            existing_link = supabase.table("interview_access_links")\
                .select("*")\
                .eq("interview_id", str(interview_id))\
                .eq("is_active", True)\
                .gt("expires_at", datetime.now(timezone.utc).isoformat())\
                .execute()
            
            print(f"ðŸ” Links activos encontrados: {len(existing_link.data) if existing_link.data else 0}")
            
            # Si existe, retornar el link existente
            if existing_link.data and len(existing_link.data) > 0:
                print("âœ… Retornando link existente")
                return existing_link.data[0]
            
            # Generar nuevo token
            print("ðŸ“ Paso 3: Generando token...")
            access_token = MagicLinkManager.generate_secure_token()
            print(f"âœ… Token generado: {access_token[:10]}... (longitud: {len(access_token)})")
            
            # Calcular fecha de expiraciÃ³n
            print("ðŸ“ Paso 4: Calculando fecha de expiraciÃ³n...")
            expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)
            print(f"âœ… Expira en: {expires_at.isoformat()}")
            
            # Crear registro en la base de datos
            print("ðŸ“ Paso 5: Preparando datos para insertar...")
            link_data = {
                "interview_id": str(interview_id),
                "candidate_id": str(candidate_id) if candidate_id else None,
                "access_token": access_token,
                "created_by": str(user_id),
                "expires_at": expires_at.isoformat(),
                "is_active": True,
                "access_count": 0,
                "metadata": metadata or {}
            }
            
            print("ðŸ” Datos a insertar:")
            for key, value in link_data.items():
                print(f"  - {key}: {value} (tipo: {type(value).__name__})")
            
            print("ðŸ“ Paso 6: Insertando en Supabase...")
            response = supabase.table("interview_access_links")\
                .insert(link_data)\
                .execute()
            
            print(f"ðŸ” Respuesta de Supabase: {response}")
            print(f"ðŸ” response.data: {response.data}")
            
            if not response.data:
                print("âŒ ERROR: No se recibieron datos de Supabase")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Error al crear magic link - sin datos de respuesta"
                )
            
            print("="*60)
            print("âœ… Â¡Magic link creado exitosamente!")
            print(f"âœ… Link ID: {response.data[0].get('id')}")
            print("="*60)
            
            return response.data[0]
            
        except HTTPException:
            print("âŒ HTTPException capturada, re-lanzando...")
            raise
        except Exception as e:
            print("="*60)
            print(f"âŒ ERROR CRÃTICO: {type(e).__name__}")
            print(f"âŒ Mensaje: {str(e)}")
            print("âŒ Traceback completo:")
            import traceback
            traceback.print_exc()
            print("="*60)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear magic link: {str(e)}"
            )
    
    @staticmethod
    async def validate_magic_link(
        access_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validar un magic link y obtener datos de la entrevista
        
        Args:
            access_token: Token de acceso
            ip_address: IP del cliente (opcional)
            user_agent: User agent del navegador (opcional)
            
        Returns:
            Diccionario con datos de la entrevista y candidato
        """
        try:
            # Buscar el link por token
            link_response = supabase.table("interview_access_links")\
                .select("*")\
                .eq("access_token", access_token)\
                .eq("is_active", True)\
                .single()\
                .execute()
            
            if not link_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Link de acceso no vÃƒÂ¡lido o expirado"
                )
            
            link_data = link_response.data
            
            # Verificar expiraciÃƒÂ³n
            expires_at = datetime.fromisoformat(link_data["expires_at"].replace("Z", "+00:00"))
            if expires_at < datetime.now(timezone.utc):
                # Desactivar link expirado
                supabase.table("interview_access_links")\
                    .update({"is_active": False, "revoked_at": datetime.now(timezone.utc).isoformat()})\
                    .eq("id", link_data["id"])\
                    .execute()
                
                raise HTTPException(
                    status_code=status.HTTP_410_GONE,
                    detail="Este link ha expirado"
                )
            
            # Actualizar estadÃƒÂ­sticas de acceso
            update_data = {
                "access_count": link_data["access_count"] + 1,
                "last_accessed_at": datetime.now(timezone.utc).isoformat()
            }
            
            if ip_address:
                update_data["ip_address"] = ip_address
            if user_agent:
                update_data["user_agent"] = user_agent
            
            supabase.table("interview_access_links")\
                .update(update_data)\
                .eq("id", link_data["id"])\
                .execute()
            
            # Obtener datos de la entrevista
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", link_data["interview_id"])\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada"
                )
            
            interview_data = interview_response.data
            
            # Obtener datos del candidato si existe
            candidate_data = None
            if link_data.get("candidate_id"):
                candidate_response = supabase.table("candidates")\
                    .select("*")\
                    .eq("id", link_data["candidate_id"])\
                    .single()\
                    .execute()
                
                if candidate_response.data:
                    candidate_data = candidate_response.data
            
            return {
                "link_id": link_data["id"],
                "interview": interview_data,
                "candidate": candidate_data,
                "access_count": link_data["access_count"],
                "expires_at": link_data["expires_at"]
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al validar magic link: {str(e)}"
            )
    
    @staticmethod
    async def get_interview_links(
        interview_id: UUID,
        user_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Obtener todos los magic links de una entrevista
        
        Args:
            interview_id: ID de la entrevista
            user_id: ID del usuario
            
        Returns:
            Lista de magic links
        """
        try:
            response = supabase.table("interview_access_links")\
                .select("*")\
                .eq("interview_id", str(interview_id))\
                .eq("created_by", str(user_id))\
                .order("created_at", desc=True)\
                .execute()
            
            return response.data
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener links: {str(e)}"
            )
    
    @staticmethod
    async def revoke_magic_link(
        link_id: UUID,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Revocar (desactivar) un magic link
        
        Args:
            link_id: ID del link a revocar
            user_id: ID del usuario
            
        Returns:
            Diccionario con resultado de la operaciÃƒÂ³n
        """
        try:
            # Verificar que el link existe y pertenece al usuario
            link_response = supabase.table("interview_access_links")\
                .select("*")\
                .eq("id", str(link_id))\
                .eq("created_by", str(user_id))\
                .single()\
                .execute()
            
            if not link_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Link no encontrado"
                )
            
            # Desactivar link
            response = supabase.table("interview_access_links")\
                .update({
                    "is_active": False,
                    "revoked_at": datetime.now(timezone.utc).isoformat(),
                    "revoked_by": str(user_id)
                })\
                .eq("id", str(link_id))\
                .execute()
            
            return {
                "success": True,
                "message": "Link revocado exitosamente",
                "data": response.data[0] if response.data else None
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al revocar link: {str(e)}"
            )
    
    @staticmethod
    async def cleanup_expired_links() -> Dict[str, Any]:
        """
        Limpiar links expirados (marcarlos como inactivos)
        
        Returns:
            Diccionario con nÃƒÂºmero de links limpiados
        """
        try:
            # Obtener links expirados
            expired_response = supabase.table("interview_access_links")\
                .select("id")\
                .eq("is_active", True)\
                .lt("expires_at", datetime.now(timezone.utc).isoformat())\
                .execute()
            
            if not expired_response.data:
                return {
                    "success": True,
                    "message": "No hay links expirados",
                    "cleaned_count": 0
                }
            
            expired_ids = [link["id"] for link in expired_response.data]
            
            # Desactivar links expirados
            update_response = supabase.table("interview_access_links")\
                .update({
                    "is_active": False,
                    "revoked_at": datetime.now(timezone.utc).isoformat()
                })\
                .in_("id", expired_ids)\
                .execute()
            
            return {
                "success": True,
                "message": f"Se limpiaron {len(expired_ids)} links expirados",
                "cleaned_count": len(expired_ids)
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al limpiar links: {str(e)}"
            )
    
    @staticmethod
    async def create_bulk_magic_links(
        interview_id: UUID,
        user_id: UUID,
        candidate_ids: List[UUID],
        expires_in_days: int = 7,
        base_url: str = "http://localhost:5173"
    ) -> List[Dict[str, Any]]:
        """
        Crear múltiples magic links para una entrevista
        
        Args:
            interview_id: ID de la entrevista
            user_id: ID del usuario creador
            candidate_ids: Lista de IDs de candidatos
            expires_in_days: Días hasta expiración
            base_url: URL base para construir los links
            
        Returns:
            Lista de magic links creados con URLs completas
        """
        try:
            print("="*60)
            print("🚀 DEBUG: Creando magic links en masa")
            print(f"📋 Entrevista: {interview_id}")
            print(f"👥 Candidatos: {len(candidate_ids)}")
            print("="*60)
            
            # Verificar que la entrevista existe y pertenece al usuario
            interview_response = supabase.table("interviews")\
                .select("*")\
                .eq("id", str(interview_id))\
                .eq("user_id", str(user_id))\
                .single()\
                .execute()
            
            if not interview_response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Entrevista no encontrada o no tienes permisos"
                )
            
            # Verificar que todos los candidatos existen y pertenecen al usuario
            candidates_response = supabase.table("candidates")\
                .select("id, full_name, email")\
                .eq("created_by", str(user_id))\
                .in_("id", [str(cid) for cid in candidate_ids])\
                .execute()
            
            if len(candidates_response.data) != len(candidate_ids):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Algunos candidatos no fueron encontrados"
                )
            
            # Crear un diccionario de candidatos para acceso rápido
            candidates_dict = {c["id"]: c for c in candidates_response.data}
            
            # Calcular fecha de expiración
            expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)
            
            # Crear links para cada candidato
            created_links = []
            for candidate_id in candidate_ids:
                # Generar token único
                access_token = MagicLinkManager.generate_secure_token()
                
                # Preparar datos del link
                link_data = {
                    "interview_id": str(interview_id),
                    "candidate_id": str(candidate_id),
                    "access_token": access_token,
                    "created_by": str(user_id),
                    "expires_at": expires_at.isoformat(),
                    "is_active": True,
                    "access_count": 0,
                    "metadata": {}
                }
                
                # Insertar en la base de datos
                response = supabase.table("interview_access_links")\
                    .insert(link_data)\
                    .execute()
                
                if response.data:
                    link_info = response.data[0]
                    candidate_info = candidates_dict[str(candidate_id)]
                    
                    # Construir URL completa
                    magic_link_url = f"{base_url}/entrevista/{access_token}"
                    
                    created_links.append({
                        "id": link_info["id"],
                        "candidate_id": str(candidate_id),
                        "candidate_name": candidate_info["full_name"],
                        "candidate_email": candidate_info["email"],
                        "access_token": access_token,
                        "magic_link": magic_link_url,
                        "expires_at": link_info["expires_at"],
                        "created_at": link_info["created_at"]
                    })
                    
                    print(f"✅ Link creado para: {candidate_info['full_name']}")
            
            print("="*60)
            print(f"✅ {len(created_links)} magic links creados exitosamente")
            print("="*60)
            
            return created_links
            
        except HTTPException:
            raise
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al crear magic links en masa: {str(e)}"
            )
    
    @staticmethod
    def build_magic_link_url(
        access_token: str,
        base_url: str = "http://localhost:5173"
    ) -> str:
        """
        Construir URL completa del magic link
        
        Args:
            access_token: Token de acceso
            base_url: URL base de la aplicaciÃƒÂ³n frontend
            
        Returns:
            URL completa del magic link
        """
        return f"{base_url}/entrevista/{access_token}"
    
    @staticmethod
    async def get_link_statistics(
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Obtener estadÃƒÂ­sticas de magic links del usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Diccionario con estadÃƒÂ­sticas
        """
        try:
            # Total de links creados
            total_response = supabase.table("interview_access_links")\
                .select("id", count="exact")\
                .eq("created_by", str(user_id))\
                .execute()
            
            # Links activos
            active_response = supabase.table("interview_access_links")\
                .select("id", count="exact")\
                .eq("created_by", str(user_id))\
                .eq("is_active", True)\
                .gt("expires_at", datetime.now(timezone.utc).isoformat())\
                .execute()
            
            # Links usados (access_count > 0)
            used_response = supabase.table("interview_access_links")\
                .select("id", count="exact")\
                .eq("created_by", str(user_id))\
                .gt("access_count", 0)\
                .execute()
            
            # Total de accesos
            all_links = supabase.table("interview_access_links")\
                .select("access_count")\
                .eq("created_by", str(user_id))\
                .execute()
            
            total_accesses = sum(link.get("access_count", 0) for link in all_links.data)
            
            return {
                "total_links": total_response.count or 0,
                "active_links": active_response.count or 0,
                "used_links": used_response.count or 0,
                "total_accesses": total_accesses
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al obtener estadÃƒÂ­sticas: {str(e)}"
            )