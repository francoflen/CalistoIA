"""
Modelos de Datos para Calisto IA
Versión: 4.0
Actualizado: 2025-10-22
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum
from uuid import UUID

# ============================================================================
# ENUMS
# ============================================================================

class InterviewType(str, Enum):
    """Tipos de entrevista"""
    technical = "technical"
    behavioral = "behavioral"
    mixed = "mixed"

class InterviewStatus(str, Enum):
    """Estados de entrevista"""
    created = "created"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"

class GenderType(str, Enum):
    """Tipos de género"""
    male = "male"
    female = "female"
    other = "other"
    prefer_not_to_say = "prefer_not_to_say"

class ExperienceLevel(str, Enum):
    """Niveles de experiencia"""
    entry = "entry"
    junior = "junior"
    mid = "mid"
    senior = "senior"
    expert = "expert"

class CompetencyLevel(str, Enum):
    """Niveles de competencia"""
    basic = "basic"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"

class CandidateStatus(str, Enum):
    """Estados de candidato"""
    active = "active"
    inactive = "inactive"
    hired = "hired"
    rejected = "rejected"
    in_process = "in_process"

class MessageRole(str, Enum):
    """Roles en mensajes de chat"""
    system = "system"
    assistant = "assistant"
    user = "user"

# ============================================================================
# MODELOS BASE Y DE AUTENTICACIÓN
# ============================================================================

class UserBase(BaseModel):
    """Modelo base de usuario"""
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)

class UserRegister(UserBase):
    """Modelo para registro de usuario"""
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    """Modelo para login"""
    email: EmailStr
    password: str

class User(UserBase):
    """Modelo de usuario completo"""
    id: UUID
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    """Modelo de token JWT"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800

# ============================================================================
# MODELOS DE CANDIDATOS
# ============================================================================

class CandidateBase(BaseModel):
    """Modelo base de candidato"""
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=50)
    birth_date: Optional[date] = None
    gender: Optional[GenderType] = None
    
    # Información profesional
    current_position: Optional[str] = Field(None, max_length=255)
    current_company: Optional[str] = Field(None, max_length=255)
    years_of_experience: int = Field(default=0, ge=0)
    experience_level: ExperienceLevel = ExperienceLevel.entry
    
    # Educación
    education_level: Optional[str] = Field(None, max_length=100)
    university: Optional[str] = Field(None, max_length=255)
    degree: Optional[str] = Field(None, max_length=255)
    
    # Redes sociales
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    
    # Ubicación
    country: str = Field(default="Chile", max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    
    # Estado y notas
    status: CandidateStatus = CandidateStatus.active
    notes: Optional[str] = None
    tags: List[str] = Field(default_factory=list)

class CandidateCreate(CandidateBase):
    """Modelo para crear candidato"""
    pass

class CandidateUpdate(BaseModel):
    """Modelo para actualizar candidato"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birth_date: Optional[date] = None
    gender: Optional[GenderType] = None
    current_position: Optional[str] = None
    current_company: Optional[str] = None
    years_of_experience: Optional[int] = None
    experience_level: Optional[ExperienceLevel] = None
    education_level: Optional[str] = None
    university: Optional[str] = None
    degree: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    status: Optional[CandidateStatus] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None

class Candidate(CandidateBase):
    """Modelo completo de candidato"""
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    last_interview_at: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        from_attributes = True

class CandidateWithStats(Candidate):
    """Candidato con estadísticas"""
    total_interviews: int = 0
    completed_interviews: int = 0
    average_score: Optional[float] = None

# ============================================================================
# MODELOS DE COMPETENCIAS
# ============================================================================

class CompetencyBase(BaseModel):
    """Modelo base de competencia"""
    name: str = Field(..., min_length=3, max_length=255)
    code: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)

class CompetencyCreate(CompetencyBase):
    """Modelo para crear competencia"""
    level_definitions: Dict[str, str] = Field(default_factory=dict)
    suggested_questions: Dict[str, List[str]] = Field(default_factory=dict)
    evaluation_criteria: List[str] = Field(default_factory=list)

class Competency(CompetencyBase):
    """Modelo completo de competencia"""
    id: UUID
    level_definitions: Dict[str, str]
    suggested_questions: Dict[str, List[str]]
    evaluation_criteria: List[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ============================================================================
# MODELOS DE PERFILES DE PUESTO
# ============================================================================

class CompetencyConfig(BaseModel):
    """Configuración de competencia en perfil"""
    weight: float = Field(..., ge=0, le=1)
    minimum_level: CompetencyLevel

class JobProfileBase(BaseModel):
    """Modelo base de perfil de puesto"""
    name: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    department: Optional[str] = Field(None, max_length=100)
    seniority_level: ExperienceLevel = ExperienceLevel.mid
    required_experience_years: int = Field(default=0, ge=0)
    required_education: Optional[str] = Field(None, max_length=255)
    required_skills: List[str] = Field(default_factory=list)
    competencies_config: Dict[str, CompetencyConfig]
    custom_questions: List[str] = Field(default_factory=list)
    estimated_interview_duration: int = Field(default=30, ge=5, le=180)
    
    @validator('competencies_config')
    def validate_weights_sum(cls, v):
        """Validar que los pesos sumen aproximadamente 1.0"""
        total_weight = sum(comp.weight for comp in v.values())
        if not (0.95 <= total_weight <= 1.05):
            raise ValueError('La suma de los pesos debe ser aproximadamente 1.0')
        return v

class JobProfileCreate(JobProfileBase):
    """Modelo para crear perfil de puesto"""
    pass

class JobProfileUpdate(BaseModel):
    """Modelo para actualizar perfil de puesto"""
    name: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    seniority_level: Optional[ExperienceLevel] = None
    required_experience_years: Optional[int] = None
    required_education: Optional[str] = None
    required_skills: Optional[List[str]] = None
    competencies_config: Optional[Dict[str, CompetencyConfig]] = None
    custom_questions: Optional[List[str]] = None
    estimated_interview_duration: Optional[int] = None
    is_active: Optional[bool] = None

class JobProfile(JobProfileBase):
    """Modelo completo de perfil de puesto"""
    id: UUID
    is_active: bool
    is_template: bool
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        from_attributes = True

# ============================================================================
# MODELOS DE ENTREVISTAS
# ============================================================================

class CreateInterviewRequest(BaseModel):
    """Solicitud para crear entrevista"""
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = None
    interview_type: InterviewType = InterviewType.mixed
    estimated_duration: int = Field(default=30, ge=5, le=180)
    
    # Relaciones opcionales
    candidate_id: Optional[UUID] = None
    job_profile_id: Optional[UUID] = None
    candidate_name: Optional[str] = None
    position_applied: Optional[str] = None

class StartInterviewRequest(BaseModel):
    """Solicitud para iniciar entrevista"""
    initial_message: Optional[str] = "Hola, estoy listo para comenzar la entrevista"

class FinishInterviewRequest(BaseModel):
    """Solicitud para finalizar entrevista"""
    finish_reason: Optional[str] = "completed"
    user_feedback: Optional[str] = None

class InterviewSummary(BaseModel):
    """Resumen de entrevista"""
    id: UUID
    title: str
    status: InterviewStatus
    interview_type: str = "mixed"
    created_at: datetime
    candidate_name: Optional[str] = None
    position_applied: Optional[str] = None

class InterviewResponse(BaseModel):
    """Respuesta de entrevista completa"""
    id: UUID
    title: str
    description: Optional[str]
    interview_type: str = "mixed"
    status: InterviewStatus
    user_id: UUID
    user_name: Optional[str] = None
    candidate_id: Optional[UUID] = None
    job_profile_id: Optional[UUID] = None
    candidate_name: Optional[str] = None
    position_applied: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    updated_at: datetime
    estimated_duration: int
    actual_duration: Optional[int] = None
    questions_count: int
    current_question: Optional[str] = None
    finish_reason: Optional[str] = None
    user_feedback: Optional[str] = None
    
    class Config:
        from_attributes = True

class InterviewListResponse(BaseModel):
    """Respuesta con lista de entrevistas"""
    success: bool = True
    data: List[InterviewSummary]
    total: int
    page: int
    limit: int

# ============================================================================
# MODELOS DE CHAT Y MENSAJES
# ============================================================================

class ChatMessage(BaseModel):
    """Mensaje de chat"""
    role: MessageRole
    content: str
    timestamp: Optional[datetime] = None

class ChatMessageCreate(BaseModel):
    """Crear mensaje de chat"""
    role: MessageRole
    content: str

class SendMessageRequest(BaseModel):
    """Solicitud para enviar mensaje"""
    message: str = Field(..., min_length=1)

class ChatResponse(BaseModel):
    """Respuesta de chat"""
    message: str
    role: MessageRole = MessageRole.assistant
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)

# ============================================================================
# MODELOS DE ANÁLISIS Y EVALUACIÓN
# ============================================================================

class CompetencyScore(BaseModel):
    """Puntuación de competencia"""
    competency_code: str
    competency_name: str
    score: float = Field(..., ge=0, le=100)
    level_achieved: CompetencyLevel
    evidence: List[str] = Field(default_factory=list)

class EvaluationResult(BaseModel):
    """Resultado de evaluación"""
    id: UUID
    interview_id: UUID
    competencies_scores: List[CompetencyScore]
    global_score: float = Field(..., ge=0, le=100)
    strengths: List[str]
    areas_for_improvement: List[str]
    recommendations: List[str]
    performance_prediction: Optional[float] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ProsodicAnalysis(BaseModel):
    """Análisis prosódico de audio"""
    pitch_mean: float
    pitch_std: float
    intensity_mean: float
    speaking_rate: float
    pause_count: int
    fluency_score: float = Field(..., ge=0, le=100)
    confidence_score: float = Field(..., ge=0, le=100)
    nervousness_index: float = Field(..., ge=0, le=100)

# ============================================================================
# MODELOS DE ESTADÍSTICAS Y DASHBOARDS
# ============================================================================

class DashboardStats(BaseModel):
    """Estadísticas para dashboard"""
    totalEntrevistas: int = 0
    entrevistasActivas: int = 0
    entrevistasCompletadas: int = 0
    candidatosEvaluados: int = 0
    promedioScore: float = 0.0

class UserStatistics(BaseModel):
    """Estadísticas de usuario"""
    total_interviews: int
    completed_interviews: int
    active_interviews: int
    total_candidates: int
    average_interview_score: float
    average_interview_duration: int
    last_interview_date: Optional[datetime] = None

# ============================================================================
# MODELOS DE RESPUESTA GENÉRICA
# ============================================================================

class APIResponse(BaseModel):
    """Respuesta genérica de API"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

class PaginatedResponse(BaseModel):
    """Respuesta paginada genérica"""
    success: bool = True
    data: List[Any]
    total: int
    page: int
    limit: int
    has_next: bool
    has_prev: bool

# ============================================================================
# MODELOS DE REPORTES
# ============================================================================

class ReportFormat(str, Enum):
    """Formatos de reporte"""
    pdf = "pdf"
    excel = "excel"
    json = "json"

class ReportRequest(BaseModel):
    """Solicitud de reporte"""
    interview_ids: List[UUID]
    format: ReportFormat = ReportFormat.pdf
    include_prosodic: bool = True
    include_competencies: bool = True

class ReportResponse(BaseModel):
    """Respuesta de reporte"""
    success: bool
    report_url: Optional[str] = None
    report_data: Optional[Dict[str, Any]] = None
    generated_at: datetime