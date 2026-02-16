"""
🎯 CALISTO IA - SCRIPT DE DEMOSTRACIÓN COMPLETA (CORREGIDO)
===========================================================
Pobla datos realistas para demostrar TODAS las funcionalidades

EJECUCIÓN:
    python demo_completo_CORREGIDO.py
"""

import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

from supabase import create_client

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

print("="*60)
print("🚀 CALISTO IA - POBLACIÓN DE DATOS PARA DEMO")
print("="*60)

# ==================== CONFIGURACIÓN ====================

# Usuario de demostración (usa tu usuario real)
# Cambia esto por el email de tu cuenta
USER_EMAIL = "francoflenx@gmail.com"  # ← CAMBIA ESTO

# ==================== DATOS DE CANDIDATOS ====================

CANDIDATOS = [
    {
        "full_name": "María González",
        "email": "maria.gonzalez@ejemplo.com",
        "phone": "+56912345678",
        "current_position": "Full Stack Developer",
        "current_company": "Tech Solutions",
        "years_of_experience": 5,
        "experience_level": "senior",
        "education_level": "Ingeniería",
        "university": "Universidad de Chile",
        "degree": "Ingeniería en Computación",
        "country": "Chile",
        "city": "Santiago",
        "status": "active",
        "linkedin_url": "https://linkedin.com/in/mariagonzalez",
        "github_url": "https://github.com/mgonzalez"
    },
    {
        "full_name": "Juan Pérez",
        "email": "juan.perez@ejemplo.com",
        "phone": "+56987654321",
        "current_position": "Backend Developer",
        "current_company": "StartupCL",
        "years_of_experience": 3,
        "experience_level": "mid",
        "education_level": "Ingeniería",
        "university": "Universidad Adolfo Ibáñez",
        "degree": "Ingeniería Civil en Computación",
        "country": "Chile",
        "city": "Viña del Mar",
        "status": "in_process",
        "linkedin_url": "https://linkedin.com/in/juanperez"
    },
    {
        "full_name": "Ana Silva",
        "email": "ana.silva@ejemplo.com",
        "phone": "+56911223344",
        "current_position": "Data Engineer",
        "current_company": "Big Data Corp",
        "years_of_experience": 7,
        "experience_level": "senior",
        "education_level": "Magíster",
        "university": "PUC",
        "degree": "Ingeniería en Datos",
        "country": "Chile",
        "city": "Santiago",
        "status": "active",
        "linkedin_url": "https://linkedin.com/in/anasilva"
    },
    {
        "full_name": "Carlos Rojas",
        "email": "carlos.rojas@ejemplo.com",
        "phone": "+56922334455",
        "current_position": "Junior Developer",
        "current_company": "Code Academy",
        "years_of_experience": 1,
        "experience_level": "junior",
        "education_level": "Técnico",
        "university": "Duoc UC",
        "degree": "Técnico en Programación",
        "country": "Chile",
        "city": "Concepción",
        "status": "active"
    },
    {
        "full_name": "Sofía Martínez",
        "email": "sofia.martinez@ejemplo.com",
        "phone": "+56933445566",
        "current_position": "DevOps Engineer",
        "current_company": "Cloud Services",
        "years_of_experience": 4,
        "experience_level": "mid",
        "education_level": "Ingeniería",
        "university": "UTFSM",
        "degree": "Ingeniería en Informática",
        "country": "Chile",
        "city": "Valparaíso",
        "status": "in_process"
    }
]

# ==================== DATOS DE ENTREVISTAS ====================

ENTREVISTAS = [
    {
        "title": "Entrevista Técnica Full Stack",
        "description": "Evaluación de habilidades técnicas en desarrollo web full stack, incluyendo React, Python, FastAPI y bases de datos.",
        "interview_type": "technical",
        "estimated_duration": 45,
        "position_applied": "Desarrollador Full Stack Senior",
        "candidate_name": "Sin especificar",
        "status": "created",
        "questions_count": 0
    },
    {
        "title": "Evaluación Cultural y Valores",
        "description": "Evaluación de fit cultural, valores de la empresa y habilidades blandas del candidato.",
        "interview_type": "behavioral",
        "estimated_duration": 30,
        "position_applied": "Desarrollador Full Stack Senior",
        "candidate_name": "Sin especificar",
        "status": "created",
        "questions_count": 0
    },
    {
        "title": "Entrevista Técnica Data Engineer",
        "description": "Evaluación de conocimientos en Big Data, Cloud, pipelines de datos y machine learning básico.",
        "interview_type": "technical",
        "estimated_duration": 60,
        "position_applied": "Ingeniero de Datos Senior",
        "candidate_name": "Sin especificar",
        "status": "created",
        "questions_count": 0
    }
]

# ==================== FUNCIONES ====================

def obtener_user_id():
    """Obtener el user_id del usuario actual"""
    try:
        response = supabase.table("users").select("*").eq("email", USER_EMAIL).execute()
        
        if response.data and len(response.data) > 0:
            return response.data[0]["id"]
        else:
            print(f"❌ No se encontró usuario con email: {USER_EMAIL}")
            print("   Por favor actualiza USER_EMAIL en el script con tu email real")
            return None
    except Exception as e:
        print(f"❌ Error obteniendo user_id: {e}")
        return None


def crear_candidatos(user_id):
    """Crear candidatos de demostración"""
    print("\n👥 Creando candidatos...")
    print("-" * 60)
    
    candidatos_creados = []
    
    for candidato in CANDIDATOS:
        try:
            # Verificar si ya existe
            existing = supabase.table("candidates")\
                .select("*")\
                .eq("email", candidato["email"])\
                .eq("created_by", user_id)\
                .execute()
            
            if existing.data:
                print(f"⚠️  Ya existe: {candidato['full_name']}")
                candidatos_creados.append(existing.data[0])
                continue
            
            # Agregar created_by
            candidato["created_by"] = user_id
            
            # Crear candidato
            response = supabase.table("candidates").insert(candidato).execute()
            
            if response.data:
                candidatos_creados.append(response.data[0])
                print(f"✅ Creado: {candidato['full_name']}")
            
        except Exception as e:
            print(f"❌ Error con {candidato['full_name']}: {e}")
    
    print(f"\n📊 Total candidatos: {len(candidatos_creados)}")
    return candidatos_creados


def crear_entrevistas(user_id):
    """Crear entrevistas de demostración"""
    print("\n📋 Creando entrevistas...")
    print("-" * 60)
    
    entrevistas_creadas = []
    
    for entrevista in ENTREVISTAS:
        try:
            # Verificar si ya existe
            existing = supabase.table("interviews")\
                .select("*")\
                .eq("title", entrevista["title"])\
                .eq("user_id", user_id)\
                .execute()
            
            if existing.data:
                print(f"⚠️  Ya existe: {entrevista['title']}")
                entrevistas_creadas.append(existing.data[0])
                continue
            
            # Agregar user_id y created_at
            entrevista["user_id"] = user_id
            entrevista["created_at"] = datetime.now().isoformat()
            
            # Crear entrevista
            response = supabase.table("interviews").insert(entrevista).execute()
            
            if response.data:
                entrevistas_creadas.append(response.data[0])
                print(f"✅ Creada: {entrevista['title']}")
            
        except Exception as e:
            print(f"❌ Error con {entrevista['title']}: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n📊 Total entrevistas: {len(entrevistas_creadas)}")
    return entrevistas_creadas


def crear_sesion_completada(user_id, entrevista_id, candidato_id):
    """Crear una sesión de entrevista completada (para mostrar resultados)"""
    print("\n📝 Creando sesión completada para demo...")
    print("-" * 60)
    
    try:
        # Verificar si ya existe una sesión completada
        existing = supabase.table("interview_sessions")\
            .select("*")\
            .eq("interview_id", entrevista_id)\
            .eq("candidate_id", candidato_id)\
            .eq("status", "completed")\
            .execute()
        
        if existing.data:
            print(f"⚠️  Ya existe sesión completada")
            return existing.data[0]["id"]
        
        # Crear sesión
        sesion = {
            "interview_id": entrevista_id,
            "candidate_id": candidato_id,
            "user_id": user_id,
            "status": "completed",
            "started_at": (datetime.now() - timedelta(hours=2)).isoformat(),
            "completed_at": (datetime.now() - timedelta(hours=1, minutes=30)).isoformat(),
            "duration_minutes": 30
        }
        
        response = supabase.table("interview_sessions").insert(sesion).execute()
        
        if response.data:
            sesion_id = response.data[0]["id"]
            print(f"✅ Sesión creada: {sesion_id}")
            
            # Crear algunos mensajes de ejemplo
            mensajes = [
                {
                    "session_id": sesion_id,
                    "role": "assistant",
                    "content": "Hola, bienvenido a la entrevista. Por favor cuéntame sobre tu experiencia.",
                    "created_at": (datetime.now() - timedelta(hours=2)).isoformat()
                },
                {
                    "session_id": sesion_id,
                    "role": "user",
                    "content": "Tengo 5 años de experiencia en desarrollo web, trabajando con React y Python.",
                    "created_at": (datetime.now() - timedelta(hours=1, minutes=58)).isoformat()
                },
                {
                    "session_id": sesion_id,
                    "role": "assistant",
                    "content": "Excelente. ¿Puedes describir un proyecto desafiante en el que hayas trabajado?",
                    "created_at": (datetime.now() - timedelta(hours=1, minutes=55)).isoformat()
                },
                {
                    "session_id": sesion_id,
                    "role": "user",
                    "content": "Trabajé en un sistema de e-commerce donde optimicé el rendimiento reduciendo el tiempo de carga en 60%.",
                    "created_at": (datetime.now() - timedelta(hours=1, minutes=50)).isoformat()
                }
            ]
            
            supabase.table("chat_messages").insert(mensajes).execute()
            print(f"✅ Mensajes de ejemplo creados")
            
            return sesion_id
    except Exception as e:
        print(f"❌ Error creando sesión: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Función principal"""
    print("\n1️⃣ Obteniendo usuario...")
    user_id = obtener_user_id()
    
    if not user_id:
        print("\n❌ No se pudo continuar sin user_id")
        print("   Actualiza la variable USER_EMAIL en el script")
        return
    
    print(f"✅ Usuario ID: {user_id}")
    
    # Crear candidatos
    candidatos = crear_candidatos(user_id)
    
    # Crear entrevistas
    entrevistas = crear_entrevistas(user_id)
    
    # Crear 1 sesión completada para demo de resultados
    if candidatos and entrevistas:
        crear_sesion_completada(
            user_id,
            entrevistas[0]["id"],
            candidatos[0]["id"]
        )
    
    # Resumen final
    print("\n" + "="*60)
    print("✅ POBLACIÓN COMPLETADA")
    print("="*60)
    print(f"\n📊 Resumen:")
    print(f"   • Candidatos creados: {len(candidatos)}")
    print(f"   • Entrevistas creadas: {len(entrevistas)}")
    print(f"   • Sesiones de ejemplo: 1 (completada)")
    print("\n🎯 Sistema listo para demostración completa!")
    print("="*60)


if __name__ == "__main__":
    main()