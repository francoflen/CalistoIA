from fastapi import FastAPI, HTTPException, status, Depends, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from datetime import datetime, timedelta
from typing import Optional
import uvicorn
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional


# Cargar variables de entorno
load_dotenv()

# Importar mÃ³dulos
from .models import (
    UserRegister, UserLogin, User, Token, APIResponse,
    CreateInterviewRequest, InterviewResponse, InterviewSummary,
    StartInterviewRequest, FinishInterviewRequest, InterviewListResponse,
    InterviewStatus, InterviewType,CandidateCreate, CandidateUpdate, Candidate, CandidateWithStats,
    CandidateStatus, CompetencyLevel, PaginatedResponse
)
from .auth import AuthManager, get_current_active_user, get_all_users_count, get_active_users_count
from .interviews import InterviewManager
from .database import init_database, get_db_stats, supabase
from .chat_routes import router as chat_router
from .gemini_ai import test_gemini_connection
from .candidates import CandidateManager
from .monet_evaluator import MONETEvaluator
from .report_generator import CalistoReportGenerator
from .magic_links import MagicLinkManager   

# Crear la aplicaciÃ³n FastAPI
app = FastAPI(
    title="Calisto IA - Sistema de Entrevistas",
    description="API para entrevistas conversacionales con anÃ¡lisis de IA y anÃ¡lisis prosÃ³dico",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== EVENTOS DE STARTUP/SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Inicializar conexiones al iniciar la aplicaciÃ³n"""
    try:
        init_database()
        await test_gemini_connection()
        print("âœ… Calisto IA - Sistema iniciado correctamente")
        print(f"ðŸ“Š EstadÃ­sticas de BD: {get_db_stats()}")
    except Exception as e:
        print(f"âŒ Error al iniciar el sistema: {str(e)}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Limpieza al cerrar la aplicaciÃ³n"""
    print("ðŸ”´ Calisto IA - Sistema detenido")

# ==================== ENDPOINTS BÃSICOS ====================

@app.get("/")
async def root():
    """Endpoint raÃ­z con informaciÃ³n del sistema"""
    return {
        "name": "Calisto IA",
        "message": "Sistema de Entrevistas Conversacionales con IA",
        "timestamp": datetime.now().isoformat(),
        "status": "online",
        "version": "3.0.0",
        "database": "Supabase PostgreSQL",
        "features": [
            "âœ… AutenticaciÃ³n JWT",
            "âœ… GestiÃ³n de Usuarios",
            "âœ… CRUD Entrevistas",
            "âœ… Base de datos persistente",
            "ðŸ”„ IA Conversacional (prÃ³ximamente)",
            "ðŸ”„ AnÃ¡lisis ProsÃ³dico (prÃ³ximamente)",
            "ðŸ”„ Sistema MONET (prÃ³ximamente)",
            "ðŸ”„ Reportes (prÃ³ximamente)"
        ]
    }

@app.get("/health")
async def health_check():
    """Verificar estado de salud del sistema"""
    try:
        db_stats = get_db_stats()
        is_healthy = db_stats.get("connection_status") == "connected"
        
        return {
            "status": "healthy" if is_healthy else "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "service": "calisto-ia-api",
            "version": "3.0.0",
            "database": db_stats
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }

# ==================== ENDPOINTS DE AUTENTICACIÃ“N ====================

@app.post("/register", response_model=APIResponse, tags=["Authentication"])
async def register(user_data: UserRegister):
    """
    Registrar nuevo usuario
    
    - **email**: Email Ãºnico del usuario
    - **password**: ContraseÃ±a (mÃ­nimo 6 caracteres)
    - **full_name**: Nombre completo (mÃ­nimo 2 caracteres)
    """
    try:
        # Validaciones bÃ¡sicas
        if len(user_data.password) < 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La contraseÃ±a debe tener al menos 6 caracteres"
            )
        
        if len(user_data.full_name.strip()) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El nombre debe tener al menos 2 caracteres"
            )
        
        # Registrar usuario
        user = await AuthManager.register_user(
            email=user_data.email.lower(),
            password=user_data.password,
            full_name=user_data.full_name.strip()
        )
        
        return APIResponse(
            success=True,
            message="Usuario registrado exitosamente",
            data=user
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

@app.post("/login", response_model=Token, tags=["Authentication"])
async def login(user_credentials: UserLogin):
    """
    Autenticar usuario y obtener token JWT
    
    - **email**: Email del usuario
    - **password**: ContraseÃ±a
    
    Retorna un token de acceso vÃ¡lido por 30 minutos
    """
    try:
        # Autenticar usuario
        user = await AuthManager.authenticate_user(
            email=user_credentials.email.lower(),
            password=user_credentials.password
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email o contraseÃ±a incorrectos",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Crear token de acceso
        access_token_expires = timedelta(minutes=30)
        access_token = AuthManager.create_access_token(
            data={"sub": user["email"]}, 
            expires_delta=access_token_expires
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=1800  # 30 minutos en segundos
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error interno del servidor: {str(e)}"
        )

# ==================== ENDPOINTS DE USUARIO ====================

@app.get("/me", response_model=User, tags=["Users"])
async def get_current_user_profile(current_user: dict = Depends(get_current_active_user)):
    """Obtener perfil del usuario actual (requiere autenticaciÃ³n)"""
    return User(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        created_at=current_user["created_at"],
        is_active=current_user["is_active"]
    )

@app.get("/users/stats", tags=["Users"])
async def get_users_stats(current_user: dict = Depends(get_current_active_user)):
    """EstadÃ­sticas de usuarios del sistema (requiere autenticaciÃ³n)"""
    total_users = await get_all_users_count()
    active_users = await get_active_users_count()
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "requesting_user": current_user["email"],
        "timestamp": datetime.now().isoformat()
    }

# ==================== ENDPOINTS DE ENTREVISTAS ====================

@app.post("/interviews", response_model=InterviewResponse, tags=["Interviews"])
async def create_interview(
    interview_data: CreateInterviewRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Crear nueva entrevista
    
    - **title**: TÃ­tulo de la entrevista (mÃ­nimo 3 caracteres)
    - **description**: DescripciÃ³n opcional
    - **interview_type**: technical | behavioral | mixed
    - **estimated_duration**: DuraciÃ³n estimada en minutos (5-180)
    """
    try:
        interview = await InterviewManager.create_interview(
            user_id=current_user["id"],
            interview_data=interview_data
        )
        return interview
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear entrevista: {str(e)}"
        )

@app.get("/interviews", response_model=InterviewListResponse, tags=["Interviews"])
async def get_my_interviews(
    status_filter: Optional[InterviewStatus] = None,
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener mis entrevistas con paginaciÃ³n y filtros
    
    - **status_filter**: Filtrar por estado (created | in_progress | completed | cancelled)
    - **page**: NÃºmero de pÃ¡gina (default: 1)
    - **limit**: Registros por pÃ¡gina (default: 10, max: 50)
    """
    try:
        if page < 1:
            page = 1
        if limit < 1 or limit > 50:
            limit = 10
        
        interviews, total = await InterviewManager.get_user_interviews(
            user_id=current_user["id"],
            status_filter=status_filter,
            page=page,
            limit=limit
        )
        
        return InterviewListResponse(
            success=True,
            data=interviews,
            total=total,
            page=page,
            limit=limit
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener entrevistas: {str(e)}"
        )

@app.get("/interviews/{interview_id}", response_model=InterviewResponse, tags=["Interviews"])
async def get_interview(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Obtener detalles de una entrevista especÃ­fica"""
    return await InterviewManager.get_interview(interview_id, current_user["id"])

@app.post("/interviews/{interview_id}/start", response_model=InterviewResponse, tags=["Interviews"])
async def start_interview(
    interview_id: str,
    start_data: StartInterviewRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Iniciar entrevista
    
    Cambia el estado a 'in_progress' y genera la primera pregunta
    """
    return await InterviewManager.start_interview(interview_id, current_user["id"], start_data)

@app.post("/interviews/{interview_id}/finish", response_model=InterviewResponse, tags=["Interviews"])
async def finish_interview(
    interview_id: str,
    finish_data: FinishInterviewRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Finalizar entrevista
    
    Cambia el estado a 'completed' y calcula la duraciÃ³n real
    """
    return await InterviewManager.finish_interview(interview_id, current_user["id"], finish_data)

@app.delete("/interviews/{interview_id}", tags=["Interviews"])
async def delete_interview(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Eliminar entrevista
    
    Solo se pueden eliminar entrevistas en estado 'created'
    """
    await InterviewManager.delete_interview(interview_id, current_user["id"])
    return APIResponse(
        success=True,
        message="Entrevista eliminada exitosamente"
    )

@app.get("/interviews/stats/summary", tags=["Interviews"])
async def get_interview_stats(
    current_user: dict = Depends(get_current_active_user)
):
    """Obtener estadÃ­sticas de mis entrevistas"""
    stats = await InterviewManager.get_interview_stats(current_user["id"])
    return {
        "user": {
            "name": current_user["full_name"],
            "email": current_user["email"]
        },
        "stats": stats,
        "timestamp": datetime.now().isoformat()
    }

# ==================== ENDPOINTS DE CANDIDATOS ==================== NEW

@app.post("/candidates", response_model=Candidate, tags=["Candidates"])
async def create_candidate(
    candidate_data: CandidateCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Crear nuevo candidato
    
    - **full_name**: Nombre completo del candidato
    - **email**: Email Ãºnico del candidato
    - **phone**: TelÃ©fono (opcional)
    - **current_position**: PosiciÃ³n actual (opcional)
    - **years_of_experience**: AÃ±os de experiencia
    - **education_level**: Nivel educativo
    - **status**: Estado del candidato (active, inactive, etc.)
    """
    try:
        candidate = await CandidateManager.create_candidate(
            candidate_data=candidate_data,
            user_id=current_user["id"]
        )
        return candidate
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear candidato: {str(e)}"
        )


@app.get("/candidates/{candidate_id}", response_model=CandidateWithStats, tags=["Candidates"])
async def get_candidate(
    candidate_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener candidato por ID con estadÃ­sticas
    """
    try:
        from uuid import UUID
        candidate = await CandidateManager.get_candidate_with_stats(
            candidate_id=UUID(candidate_id),
            user_id=current_user["id"]
        )
        return candidate
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de candidato invÃ¡lido"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener candidato: {str(e)}"
        )


@app.get("/candidates", response_model=PaginatedResponse, tags=["Candidates"])
async def list_candidates(
    page: int = 1,
    limit: int = 10,
    status: Optional[CandidateStatus] = None,
    search: Optional[str] = None,
    tags: Optional[str] = None,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Listar candidatos con filtros y paginaciÃ³n
    
    - **page**: NÃºmero de pÃ¡gina (default: 1)
    - **limit**: Registros por pÃ¡gina (default: 10, max: 50)
    - **status**: Filtrar por estado (active, inactive, hired, rejected, in_process)
    - **search**: Buscar por nombre o email
    - **tags**: Tags separados por coma (ej: "python,senior")
    """
    try:
        # Validaciones
        if page < 1:
            page = 1
        if limit < 1 or limit > 50:
            limit = 10
        
        # Parsear tags
        tags_list = tags.split(",") if tags else None
        
        # Obtener candidatos
        candidates, total = await CandidateManager.list_candidates(
            user_id=current_user["id"],
            page=page,
            limit=limit,
            status_filter=status,
            search=search,
            tags=tags_list
        )
        
        return PaginatedResponse(
            success=True,
            data=candidates,
            total=total,
            page=page,
            limit=limit,
            has_next=(page * limit) < total,
            has_prev=page > 1
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al listar candidatos: {str(e)}"
        )


@app.put("/candidates/{candidate_id}", response_model=Candidate, tags=["Candidates"])
async def update_candidate(
    candidate_id: str,
    update_data: CandidateUpdate,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Actualizar candidato
    
    Solo se actualizan los campos proporcionados (actualizaciÃ³n parcial)
    """
    try:
        from uuid import UUID
        candidate = await CandidateManager.update_candidate(
            candidate_id=UUID(candidate_id),
            user_id=current_user["id"],
            update_data=update_data
        )
        return candidate
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de candidato invÃ¡lido"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al actualizar candidato: {str(e)}"
        )


@app.delete("/candidates/{candidate_id}", tags=["Candidates"])
async def delete_candidate(
    candidate_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Eliminar candidato
    
    No se puede eliminar si tiene entrevistas asociadas
    """
    try:
        from uuid import UUID
        await CandidateManager.delete_candidate(
            candidate_id=UUID(candidate_id),
            user_id=current_user["id"]
        )
        return APIResponse(
            success=True,
            message="Candidato eliminado exitosamente"
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de candidato invÃ¡lido"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al eliminar candidato: {str(e)}"
        )


@app.get("/candidates/{candidate_id}/interviews", tags=["Candidates"])
async def get_candidate_interviews(
    candidate_id: str,
    page: int = 1,
    limit: int = 10,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener historial de entrevistas de un candidato
    """
    try:
        from uuid import UUID
        interviews, total = await CandidateManager.get_candidate_interviews(
            candidate_id=UUID(candidate_id),
            user_id=current_user["id"],
            page=page,
            limit=limit
        )
        
        return {
            "success": True,
            "data": interviews,
            "total": total,
            "page": page,
            "limit": limit
        }
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de candidato invÃ¡lido"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener entrevistas: {str(e)}"
        )


@app.get("/candidates/stats/summary", tags=["Candidates"])
async def get_candidates_statistics(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener estadÃ­sticas generales de candidatos
    
    Retorna:
    - Total de candidatos
    - Candidatos por estado
    - Candidatos con/sin entrevistas
    """
    try:
        stats = await CandidateManager.get_candidates_statistics(
            user_id=current_user["id"]
        )
        
        return {
            "success": True,
            "data": stats,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener estadÃ­sticas: {str(e)}"
        )


@app.get("/candidates/search/quick", tags=["Candidates"])
async def search_candidates(
    q: str = Query(..., min_length=2, description="Texto a buscar"),
    limit: int = Query(10, ge=1, le=50),
    current_user: dict = Depends(get_current_active_user)
):
    """
    BÃºsqueda rÃ¡pida de candidatos
    
    Busca en nombre, email y posiciÃ³n actual
    """
    try:
        candidates = await CandidateManager.search_candidates(
            user_id=current_user["id"],
            query=q,
            limit=limit
        )
        
        return {
            "success": True,
            "data": candidates,
            "query": q,
            "count": len(candidates)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en bÃºsqueda: {str(e)}"
        )


# ==================== ENDPOINTS DE DASHBOARD MEJORADOS ====================
# Agregar estos endpoints a main.py (reemplazar los existentes)

@app.get("/api/entrevistas/stats", tags=["Dashboard"])
async def get_dashboard_stats(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener estadÃ­sticas REALES del dashboard con datos correctos
    """
    try:
        user_id = str(current_user["id"])
        
        # 1. Obtener TODAS las entrevistas del usuario
        all_interviews = supabase.table("interviews")\
            .select("id, status, created_at, completed_at")\
            .eq("user_id", user_id)\
            .execute()
        
        interviews_data = all_interviews.data or []
        
        # 2. Contar por estado
        total = len(interviews_data)
        created = len([i for i in interviews_data if i.get("status") == "created"])
        in_progress = len([i for i in interviews_data if i.get("status") == "in_progress"])
        completed = len([i for i in interviews_data if i.get("status") == "completed"])
        
        # 3. Obtener evaluaciones con scores
        interview_ids = [i["id"] for i in interviews_data]
        
        evaluations = []
        if interview_ids:
            eval_response = supabase.table("evaluations")\
                .select("interview_id, global_score")\
                .in_("interview_id", interview_ids)\
                .execute()
            evaluations = eval_response.data or []
        
        # 4. Calcular promedio REAL de scores
        scores = [e["global_score"] for e in evaluations if e.get("global_score") is not None]
        promedio_score = round(sum(scores) / len(scores), 1) if scores else 0
        
        # 5. Contar candidatos Ãºnicos evaluados
        candidates_evaluated = supabase.table("interviews")\
            .select("candidate_id")\
            .eq("user_id", user_id)\
            .eq("status", "completed")\
            .not_.is_("candidate_id", "null")\
            .execute()
        
        unique_candidates = len(set([c["candidate_id"] for c in (candidates_evaluated.data or []) if c.get("candidate_id")]))
        
        return {
            "success": True,
            "data": {
                "totalEntrevistas": total,
                "entrevistasCreadas": created,
                "entrevistasActivas": in_progress,
                "entrevistasCompletadas": completed,
                "candidatosEvaluados": unique_candidates,
                "evaluacionesGeneradas": len(evaluations),
                "promedioScore": promedio_score
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"Error en get_dashboard_stats: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "data": {
                "totalEntrevistas": 0,
                "entrevistasCreadas": 0,
                "entrevistasActivas": 0,
                "entrevistasCompletadas": 0,
                "candidatosEvaluados": 0,
                "evaluacionesGeneradas": 0,
                "promedioScore": 0
            },
            "error": str(e)
        }


@app.get("/api/entrevistas/recientes", tags=["Dashboard"])
async def get_recent_interviews_improved(
    limit: int = 50,
    offset: int = 0,
    status: Optional[str] = None,
    search: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    score_min: Optional[int] = None,
    score_max: Optional[int] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    includeScores: bool = True,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener entrevistas recientes con filtros avanzados y scores REALES
    """
    try:
        user_id = str(current_user["id"])
        
        # 1. Construir query base
        query = supabase.table("interviews")\
            .select("*", count="exact")\
            .eq("user_id", user_id)
        
        # 2. Aplicar filtro de estado
        if status and status != "all":
            query = query.eq("status", status)
        
        # 3. Aplicar filtro de bÃºsqueda
        if search:
            query = query.or_(
                f"candidate_name.ilike.%{search}%,"
                f"title.ilike.%{search}%,"
                f"position_applied.ilike.%{search}%"
            )
        
        # 4. Aplicar filtros de fecha
        if date_from:
            query = query.gte("created_at", date_from)
        if date_to:
            query = query.lte("created_at", date_to)
        
        # 5. Aplicar ordenamiento
        if sort_order == "desc":
            query = query.order(sort_by, desc=True)
        else:
            query = query.order(sort_by, desc=False)
        
        # 6. Aplicar paginaciÃ³n
        query = query.range(offset, offset + limit - 1)
        
        # 7. Ejecutar query
        interviews_response = query.execute()
        interviews = interviews_response.data or []
        total_count = interviews_response.count or 0
        
        print(f"[Dashboard] Encontradas {len(interviews)} entrevistas para usuario {user_id}")
        
        # 8. Obtener scores de evaluaciones
        interview_ids = [i["id"] for i in interviews]
        evaluations_map = {}
        
        if interview_ids and includeScores:
            eval_response = supabase.table("evaluations")\
                .select("interview_id, global_score, created_at")\
                .in_("interview_id", interview_ids)\
                .execute()
            
            for ev in (eval_response.data or []):
                evaluations_map[ev["interview_id"]] = {
                    "score": ev.get("global_score"),
                    "evaluated_at": ev.get("created_at")
                }
        
        # 9. Formatear datos para el frontend
        formatted = []
        tipo_map = {"behavioral": "Conductual", "technical": "TÃ©cnica", "mixed": "Mixta"}
        
        for idx, interview in enumerate(interviews):
            eval_data = evaluations_map.get(interview["id"], {})
            score = eval_data.get("score")
            
            # Aplicar filtro de score si se especificÃ³
            if score_min is not None and (score is None or score < score_min):
                continue
            if score_max is not None and (score is None or score > score_max):
                continue
            
            # Obtener nombre del candidato con mÃºltiples fallbacks
            candidato = (
                interview.get("candidate_name") or 
                interview.get("title") or 
                interview.get("user_name") or
                f"Entrevista #{idx + 1}"
            )
            
            # Obtener puesto con fallback
            puesto = interview.get("position_applied")
            if not puesto:
                tipo_entrevista = interview.get("interview_type", "mixed")
                puesto = tipo_map.get(tipo_entrevista, "Mixta")
            
            formatted.append({
                "id": interview["id"],
                "candidato": candidato,
                "email": "",
                "empresa": interview.get("user_name") or "Sin empresa",
                "puesto": puesto,
                "fecha": interview.get("created_at"),
                "fechaCompletada": interview.get("completed_at"),
                "score": round(score, 1) if score is not None else None,
                "estado": interview.get("status", "created"),
                "tipo": interview.get("interview_type", "mixed"),
                "duracionEstimada": interview.get("estimated_duration"),
                "duracionReal": interview.get("actual_duration"),
                "tieneEvaluacion": score is not None
            })
        
        print(f"[Dashboard] Formateadas {len(formatted)} entrevistas")
        
        return {
            "success": True,
            "data": formatted,
            "pagination": {
                "total": total_count,
                "limit": limit,
                "offset": offset,
                "hasMore": offset + len(formatted) < total_count
            }
        }
        
    except Exception as e:
        print(f"Error en get_recent_interviews: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "data": [],
            "pagination": {"total": 0, "limit": limit, "offset": offset, "hasMore": False},
            "error": str(e)
        }

@app.get("/api/dashboard/rendimiento", tags=["Dashboard"])
async def get_performance_summary(
    period: str = "month",  # day, week, month
    months_back: int = 6,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener resumen de rendimiento por perÃ­odo para grÃ¡ficos
    """
    try:
        user_id = str(current_user["id"])
        
        # Calcular fecha de inicio segÃºn perÃ­odo
        from datetime import timedelta
        
        if period == "day":
            days_back = 30
        elif period == "week":
            days_back = 12 * 7  # 12 semanas
        else:  # month
            days_back = months_back * 30
        
        start_date = (datetime.now() - timedelta(days=days_back)).isoformat()
        
        # Obtener entrevistas del perÃ­odo
        interviews_response = supabase.table("interviews")\
            .select("id, status, created_at, completed_at")\
            .eq("user_id", user_id)\
            .gte("created_at", start_date)\
            .order("created_at", desc=False)\
            .execute()
        
        interviews = interviews_response.data or []
        
        # Obtener evaluaciones
        interview_ids = [i["id"] for i in interviews]
        evaluations_map = {}
        
        if interview_ids:
            eval_response = supabase.table("evaluations")\
                .select("interview_id, global_score")\
                .in_("interview_id", interview_ids)\
                .execute()
            
            for ev in (eval_response.data or []):
                evaluations_map[ev["interview_id"]] = ev.get("global_score")
        
        # Agrupar por perÃ­odo
        from collections import defaultdict
        grouped = defaultdict(lambda: {"total": 0, "completed": 0, "scores": []})
        
        for interview in interviews:
            created = datetime.fromisoformat(interview["created_at"].replace("Z", "+00:00"))
            
            if period == "day":
                key = created.strftime("%Y-%m-%d")
                label = created.strftime("%d %b")
            elif period == "week":
                # Inicio de semana
                week_start = created - timedelta(days=created.weekday())
                key = week_start.strftime("%Y-%m-%d")
                label = f"Sem {week_start.strftime('%d %b')}"
            else:  # month
                key = created.strftime("%Y-%m")
                label = created.strftime("%b %y")
            
            grouped[key]["label"] = label
            grouped[key]["total"] += 1
            
            if interview.get("status") == "completed":
                grouped[key]["completed"] += 1
                
                score = evaluations_map.get(interview["id"])
                if score is not None:
                    grouped[key]["scores"].append(score)
        
        # Formatear resultado
        performance_data = []
        for key in sorted(grouped.keys()):
            data = grouped[key]
            avg_score = round(sum(data["scores"]) / len(data["scores"]), 1) if data["scores"] else 0
            
            performance_data.append({
                "period": key,
                "label": data["label"],
                "totalEntrevistas": data["total"],
                "completadas": data["completed"],
                "promedioScore": avg_score,
                "estado": "Excelente" if avg_score >= 80 else "Bueno" if avg_score >= 60 else "Necesita Mejora" if avg_score > 0 else "Sin evaluar"
            })
        
        return {
            "success": True,
            "data": performance_data,
            "period": period
        }
        
    except Exception as e:
        print(f"Error en get_performance_summary: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "data": [],
            "error": str(e)
        }


# ==================== INFORMACIÃ“N DE LA API ====================

@app.get("/api/info", tags=["System"])
async def api_info():
    """InformaciÃ³n completa de la API"""
    return {
        "api_name": "Calisto IA - Interview System",
        "version": "3.0.0",
        "phase": "Fase 3: Base de datos migrada a Supabase âœ…",
        "database": "Supabase PostgreSQL",
        "authentication": "JWT Bearer Token (30 min expiry)",
        "completed_features": [
            "âœ… AutenticaciÃ³n con JWT",
            "âœ… Registro y login de usuarios",
            "âœ… CRUD completo de entrevistas",
            "âœ… Estados de entrevistas (created, in_progress, completed)",
            "âœ… PaginaciÃ³n y filtros",
            "âœ… EstadÃ­sticas por usuario",
            "âœ… Base de datos persistente (Supabase)",
            "âœ… Row Level Security (RLS)",
            "âœ… Validaciones y manejo de errores"
        ],
        "next_features": [
            "ðŸ”„ IntegraciÃ³n con OpenAI GPT-4o (conversaciÃ³n IA)",
            "ðŸ”„ Sistema de chat en tiempo real",
            "ðŸ”„ Captura y anÃ¡lisis de audio",
            "ðŸ”„ AnÃ¡lisis prosÃ³dico avanzado",
            "ðŸ”„ Sistema MONET de evaluaciÃ³n de competencias",
            "ðŸ”„ Generador de reportes PDF"
        ],
        "endpoints": {
            "authentication": ["/register", "/login"],
            "users": ["/me", "/users/stats"],
            "interviews": [
                "/interviews [GET, POST]",
                "/interviews/{id} [GET]",
                "/interviews/{id}/start [POST]",
                "/interviews/{id}/finish [POST]",
                "/interviews/{id} [DELETE]",
                "/interviews/stats/summary [GET]"
            ],
            "system": ["/", "/health", "/api/info", "/docs", "/redoc"]
        },
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc"
        }
    }


@app.get("/api/perfiles", tags=["Perfiles - Temporal"])
async def get_perfiles_temp(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Endpoint temporal para perfiles de puesto
    Retorna lista de perfiles de job_profiles de Supabase
    """
    try:
        from supabase import create_client
        import os
        
        supabase = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY")
        )
        
        # Obtener perfiles activos o del usuario
        response = supabase.table("job_profiles")\
            .select("*")\
            .or_(f"is_active.eq.true,created_by.eq.{current_user['id']}")\
            .order("created_at", desc=True)\
            .execute()
        
        return {
            "success": True,
            "data": response.data,
            "total": len(response.data),
            "message": "Perfiles cargados correctamente"
        }
    except Exception as e:
        print(f"Error en get_perfiles_temp: {str(e)}")
        return {
            "success": True,
            "data": [],
            "total": 0,
            "message": "MÃ³dulo de perfiles en desarrollo"
        }

# ==================== ENDPOINTS MONET ====================

@app.post("/interviews/{interview_id}/evaluate", tags=["MONET Evaluation"])
async def evaluate_interview_monet(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Evaluar entrevista completada usando sistema MONET
    
    Genera scores automÃ¡ticos para 15 competencias laborales:
    - ComunicaciÃ³n oral
    - Liderazgo
    - Trabajo en equipo
    - ResoluciÃ³n de problemas
    - Adaptabilidad
    - OrientaciÃ³n al cliente
    - Iniciativa
    - Responsabilidad
    - GestiÃ³n del tiempo
    - Creatividad
    - Tolerancia al estrÃ©s
    - NegociaciÃ³n
    - Aprendizaje continuo
    - OrientaciÃ³n a resultados
    - Integridad
    
    **Requiere:** Entrevista en estado 'completed'
    """
    try:
        result = await MONETEvaluator.evaluar_entrevista(
            interview_id=interview_id,
            user_id=current_user["id"]
        )
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get("error", "Error al evaluar entrevista")
            )
        
        return {
            "success": True,
            "message": "EvaluaciÃ³n MONET completada exitosamente",
            "evaluation": result["evaluation"],
            "evaluation_id": result.get("evaluation_id"),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al evaluar: {str(e)}"
        )


@app.get("/interviews/{interview_id}/evaluation", tags=["MONET Evaluation"])
async def get_interview_evaluation(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener evaluaciÃ³n MONET de una entrevista
    
    Si no existe evaluaciÃ³n, retorna 404
    """
    try:
        evaluation = await MONETEvaluator.obtener_evaluacion(
            interview_id=interview_id,
            user_id=current_user["id"]
        )
        
        if not evaluation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontrÃ³ evaluaciÃ³n para esta entrevista. GenÃ©rala primero con POST /interviews/{id}/evaluate"
            )
        
        return {
            "success": True,
            "evaluation": evaluation,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener evaluaciÃ³n: {str(e)}"
        )


@app.get("/monet/competencias", tags=["MONET Evaluation"])
async def get_monet_competencias():
    """
    Obtener lista de competencias MONET evaluadas
    
    Endpoint pÃºblico para conocer quÃ© se evalÃºa
    """
    return {
        "success": True,
        "total_competencias": len(MONETEvaluator.COMPETENCIAS),
        "competencias": [
            {
                "key": key,
                "nombre": info["nombre"],
                "descripcion": info["descripcion"]
            }
            for key, info in MONETEvaluator.COMPETENCIAS.items()
        ]
    }
# ==================== ENDPOINTS DE REPORTES PDF ====================

@app.get("/interviews/{interview_id}/report/pdf", tags=["Reports"])
async def generate_interview_report_pdf(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Generar reporte PDF profesional de la entrevista"""
    try:
        from uuid import UUID
        
        # 1. Obtener entrevista
        interview = await InterviewManager.get_interview(
            interview_id=UUID(interview_id),
            user_id=UUID(str(current_user["id"]))
        )
        
        # 2. Obtener evaluaciÃ³n MONET
        evaluation = await MONETEvaluator.obtener_evaluacion(
            interview_id=interview_id,
            user_id=current_user["id"]
        )
        
        if not evaluation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Genera la evaluaciÃ³n primero con POST /interviews/{id}/evaluate"
            )
        
        # 3. Preparar datos
        candidate_name = interview.candidate_name or "Candidato"
        interview_title = interview.position_applied or interview.title
        
        evaluation_data = {
            'date': interview.completed_at.strftime('%d/%m/%Y') if interview.completed_at else datetime.now().strftime('%d/%m/%Y'),
            'duration': interview.actual_duration or interview.estimated_duration,
            'interview_type': {
                'technical': 'TÃ©cnica',
                'behavioral': 'Conductual',
                'mixed': 'TÃ©cnica y Conductual'
            }.get(interview.interview_type, 'Mixta'),
            'global_score': evaluation.get('global_score', 0),
            'strengths': evaluation.get('strengths', []),
            'areas_for_improvement': evaluation.get('areas_for_improvement', []),
            'recommendations': evaluation.get('recommendations', []),
            'competencies_scores': evaluation.get('competencies_scores', []),
        }
        
        # 4. Generar PDF
        generator = CalistoReportGenerator()
        pdf_buffer = generator.generate_report(
            candidate_name=candidate_name,
            interview_title=interview_title,
            evaluation_data=evaluation_data
        )
        
        # 5. Retornar
        filename = f"Reporte_{candidate_name.replace(' ', '_')}.pdf"
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al generar reporte: {str(e)}"
        )


@app.get("/reports/example", tags=["Reports"])
async def generate_example_report():
    """Generar reporte de ejemplo (para demos - sin autenticaciÃ³n)"""
    try:
        evaluation_data = {
            'date': datetime.now().strftime('%d/%m/%Y'),
            'duration': 35,
            'interview_type': 'TÃ©cnica y Conductual',
            'global_score': 85,
            'strengths': [
                'Excelente capacidad de comunicaciÃ³n oral',
                'Alto nivel de liderazgo demostrado',
                'Fuerte orientaciÃ³n a resultados',
            ],
            'areas_for_improvement': [
                'GestiÃ³n del tiempo en situaciones de alta presiÃ³n',
                'DelegaciÃ³n de tareas',
            ],
            'recommendations': [
                'Candidato altamente calificado para posiciones de liderazgo',
                'Recomendado para roles que requieran comunicaciÃ³n constante',
            ],
            'competencies_scores': [
                {'name': 'ComunicaciÃ³n Oral', 'score': 92, 'level_achieved': 'expert'},
                {'name': 'Liderazgo', 'score': 88, 'level_achieved': 'advanced'},
                {'name': 'Trabajo en Equipo', 'score': 85, 'level_achieved': 'advanced'},
                {'name': 'ResoluciÃ³n de Problemas', 'score': 82, 'level_achieved': 'advanced'},
            ],
        }
        
        generator = CalistoReportGenerator()
        pdf_buffer = generator.generate_report(
            candidate_name="Juan PÃ©rez GonzÃ¡lez (Demo)",
            interview_title="Desarrollador Senior Full Stack",
            evaluation_data=evaluation_data
        )
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=Reporte_Ejemplo_Calisto.pdf"}
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


# ==================== ENDPOINTS DE MAGIC LINKS ====================

class PublicChatRequest(BaseModel):
    access_token: str
    message: str

class PublicActionRequest(BaseModel):
    access_token: str
    finish_reason: Optional[str] = None


@app.post("/interviews/{interview_id}/magic-link", tags=["Magic Links"])
async def create_magic_link(
    interview_id: str,
    expires_in_days: int = Query(default=7, ge=1, le=30),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Crear un Magic Link para una entrevista
    
    Args:
        interview_id: ID de la entrevista
        expires_in_days: DÃ­as hasta expiraciÃ³n (1-30, default 7)
        current_user: Usuario autenticado
    
    Returns:
        Magic link creado con URL de acceso
    """
    try:
        print(f"[OK] Creando magic link para entrevista {interview_id}")
        print(f"[OK] Usuario: {current_user['id']}")
        print(f"[OK] Expira en: {expires_in_days} dÃ­as")
        
        # Crear magic link usando el manager
        link_data = await MagicLinkManager.create_magic_link(
            interview_id=(interview_id),
            user_id=(current_user["id"]),
            expires_in_days=expires_in_days
        )
        
        # Construir URL completa
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        magic_link_url = f"{frontend_url}/entrevista/{link_data['access_token']}"
        
        # Agregar URL al response
        link_data["magic_link"] = magic_link_url
        
        print(f"[OK] Magic link creado: {magic_link_url}")
        
        return APIResponse(
            success=True,
            message="Magic link creado exitosamente",
            data=link_data
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ID invÃ¡lido: {str(e)}"
        )
    except Exception as e:
        print(f"[ERROR] Error al crear magic link: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear magic link: {str(e)}"
        )

@app.get("/public/interview/{interview_id}", tags=["Public Interview"])
async def validate_magic_link_public(interview_id: str):
    """
    Validar un Magic Link y obtener datos de la entrevista (ENDPOINT PÃšBLICO)
    """
    try:
        print(f"[OK] Validando magic link: {interview_id[:10]}...")
        
        validation_data = await MagicLinkManager.validate_magic_link(
            interview_id=(interview_id)
        )
        
        print(f"[OK] Magic link vÃ¡lido. Interview ID: {validation_data.get('interview_id')}")
        
        return APIResponse(
            success=True,
            message="Magic link vÃ¡lido",
            data=validation_data
        )
        
    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"[ERROR] Error al validar magic link: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al validar magic link: {str(e)}"
        )

@app.get("/interviews/{interview_id}/magic-links", tags=["Magic Links"])
async def get_interview_magic_links(
    interview_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener todos los Magic Links de una entrevista
    
    Args:
        interview_id: ID de la entrevista
        current_user: Usuario autenticado
    
    Returns:
        Lista de magic links de la entrevista
    """
    try:
        links = await MagicLinkManager.get_interview_links(
            interview_id=UUID(interview_id),
            user_id=UUID(current_user["id"])
        )
        
        # Agregar URLs completas a cada link
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        for link in links:
            link["magic_link"] = f"{frontend_url}/entrevista/{link['access_token']}"
        
        return APIResponse(
            success=True,
            message="Magic links obtenidos",
            data=links
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ID invÃ¡lido: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener magic links: {str(e)}"
        )


@app.delete("/magic-links/{link_id}", tags=["Magic Links"])
async def revoke_magic_link(
    link_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Revocar (desactivar) un Magic Link
    
    Args:
        link_id: ID del magic link
        current_user: Usuario autenticado
    
    Returns:
        ConfirmaciÃ³n de revocaciÃ³n
    """
    try:
        result = await MagicLinkManager.revoke_magic_link(
            link_id=UUID(link_id),
            user_id=UUID(current_user["id"])
        )
        
        return APIResponse(
            success=True,
            message="Magic link revocado exitosamente",
            data=result
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ID invÃ¡lido: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al revocar magic link: {str(e)}"
        )


# Modelo para la request de creación masiva de magic links
class BulkMagicLinkRequest(BaseModel):
    interview_id: str
    candidate_ids: list[str]
    expires_in_days: int = 7


@app.post("/magic-links/bulk", tags=["Magic Links"])
async def create_bulk_magic_links(
    request: BulkMagicLinkRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Crear múltiples Magic Links para una entrevista
    
    Args:
        request: Objeto con interview_id, lista de candidate_ids y días de expiración
        current_user: Usuario autenticado
    
    Returns:
        Lista de magic links creados con URLs completas
    """
    try:
        from uuid import UUID
        
        print(f"[OK] Creando magic links en masa")
        print(f"[OK] Entrevista: {request.interview_id}")
        print(f"[OK] Candidatos: {len(request.candidate_ids)}")
        print(f"[OK] Usuario: {current_user['id']}")
        
        # Convertir IDs a UUID
        interview_uuid = UUID(request.interview_id)
        candidate_uuids = [UUID(cid) for cid in request.candidate_ids]
        
        # Construir URL del frontend
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        
        # Crear magic links usando el manager
        links_data = await MagicLinkManager.create_bulk_magic_links(
            interview_id=interview_uuid,
            user_id=UUID(current_user["id"]),
            candidate_ids=candidate_uuids,
            expires_in_days=request.expires_in_days,
            base_url=frontend_url
        )
        
        print(f"[OK] {len(links_data)} magic links creados exitosamente")
        
        return APIResponse(
            success=True,
            message=f"{len(links_data)} magic links creados exitosamente",
            data={
                "links": links_data,
                "count": len(links_data)
            }
        )
        
    except ValueError as e:
        print(f"[ERROR] ID inválido: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ID inválido: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Error al crear magic links en masa: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear magic links en masa: {str(e)}"
        )


@app.get("/magic-links/stats", tags=["Magic Links"])
async def get_magic_links_statistics(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Obtener estadÃ­sticas de Magic Links del usuario
    
    Args:
        current_user: Usuario autenticado
    
    Returns:
        EstadÃ­sticas de uso de magic links
    """
    try:
        stats = await MagicLinkManager.get_link_statistics(
            user_id=UUID(current_user["id"])
        )
        
        return APIResponse(
            success=True,
            message="EstadÃ­sticas obtenidas",
            data=stats
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener estadÃ­sticas: {str(e)}"
        )
# ==================== MODO DEMO ====================
@app.get("/api/demo/status", tags=["Demo"])
async def get_demo_status():
    """Verificar si el sistema tiene datos de demo"""
    try:
        # Contar entrevistas
        interviews = supabase.table("interviews").select("id").execute()
        candidates = supabase.table("candidates").select("id").execute()
        
        return {
            "success": True,
            "demo_mode": len(interviews.data) > 5,
            "total_interviews": len(interviews.data),
            "total_candidates": len(candidates.data),
            "recommended_action": "populate_data" if len(interviews.data) < 5 else "ready_for_demo"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.post("/api/demo/reset", tags=["Demo"])
async def reset_demo_data(
    current_user: dict = Depends(get_current_active_user)
):
    """Limpiar datos de demo (SOLO PARA DESARROLLO)"""
    try:
        # ADVERTENCIA: Esto borra TODO
        if os.getenv("DEBUG") != "True":
            raise HTTPException(400, "Solo disponible en modo DEBUG")
        
        # Borrar en orden por foreign keys
        supabase.table("monet_evaluations").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
        supabase.table("interview_messages").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
        supabase.table("interviews").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
        supabase.table("candidates").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()
        
        return {
            "success": True,
            "message": "Datos de demo eliminados. Ejecuta populate_demo_data.py"
        }
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")
# ==================== EJECUCIÃ“N ====================
# Incluir rutas de chat
app.include_router(chat_router)

if __name__ == "__main__":
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG
    )