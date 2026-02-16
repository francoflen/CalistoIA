"""
🎯 CALISTO IA - POBLACIÓN FINAL ADAPTATIVA
==========================================
Script definitivo adaptado a tu esquema real de BD

EJECUCIÓN:
    python populate_final.py
"""

import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
import random

print("🚀 Script de población DEFINITIVO...", flush=True)

try:
    from supabase import create_client
except ImportError:
    print("❌ pip install supabase", flush=True)
    sys.exit(1)

load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
print("✅ Conectado a Supabase\n", flush=True)

# ============================================
# 📊 DATOS DE DEMO
# ============================================

CANDIDATOS_DEMO = [
    {
        "full_name": "María González Soto",
        "email": "maria.gonzalez@demo.cl",
        "phone": "+56912345678",
        "current_position": "Full Stack Developer",
        "current_company": "Tech Solutions SA",
        "years_of_experience": 5,
        "experience_level": "senior",
        "education_level": "Ingeniería",
        "university": "Universidad de Chile",
        "degree": "Ingeniería en Computación",
        "country": "Chile",
        "city": "Santiago",
        "status": "active"
    },
    {
        "full_name": "Carlos Rodríguez Pérez",
        "email": "carlos.rodriguez@demo.cl",
        "phone": "+56923456789",
        "current_position": "Data Scientist",
        "current_company": "Analytics Corp",
        "years_of_experience": 3,
        "experience_level": "mid",
        "education_level": "Magíster",
        "university": "Universidad Católica",
        "degree": "Magíster en Data Science",
        "country": "Chile",
        "city": "Santiago",
        "status": "active"
    },
    {
        "full_name": "Ana Martínez López",
        "email": "ana.martinez@demo.cl",
        "phone": "+56934567890",
        "current_position": "Product Manager",
        "current_company": "StartupX",
        "years_of_experience": 7,
        "experience_level": "senior",
        "education_level": "Magíster",
        "university": "Universidad Adolfo Ibáñez",
        "degree": "MBA",
        "country": "Chile",
        "city": "Santiago",
        "status": "active"
    },
    {
        "full_name": "Diego Silva Torres",
        "email": "diego.silva@demo.cl",
        "phone": "+56945678901",
        "current_position": "Backend Developer",
        "current_company": "DevCorp",
        "years_of_experience": 4,
        "experience_level": "mid",
        "education_level": "Ingeniería",
        "university": "UTFSM",
        "degree": "Ingeniería Informática",
        "country": "Chile",
        "city": "Valparaíso",
        "status": "active"
    },
    {
        "full_name": "Valentina Muñoz Rojas",
        "email": "valentina.munoz@demo.cl",
        "phone": "+56956789012",
        "current_position": "UX Designer",
        "current_company": "Design Studio",
        "years_of_experience": 6,
        "experience_level": "senior",
        "education_level": "Licenciatura",
        "university": "Universidad de Valparaíso",
        "degree": "Diseño Gráfico",
        "country": "Chile",
        "city": "Viña del Mar",
        "status": "active"
    }
]

PUESTOS = [
    "Full Stack Developer Senior",
    "Data Scientist",
    "Product Manager",
    "Backend Developer",
    "UX Designer"
]

CONVERSACIONES = [
    {
        "role": "assistant",
        "content": "Bienvenido/a. ¿Podrías contarme sobre tu experiencia profesional?"
    },
    {
        "role": "user",
        "content": "Tengo varios años de experiencia con tecnologías modernas y he liderado proyectos exitosos."
    },
    {
        "role": "assistant",
        "content": "Interesante. Cuéntame sobre un proyecto desafiante que hayas desarrollado."
    },
    {
        "role": "user",
        "content": "Lideré la implementación de una arquitectura escalable que mejoró el rendimiento en 40%."
    }
]

def generar_competencias_monet():
    """Genera scores MONET realistas"""
    comps = ["comunicacion", "liderazgo", "trabajo_equipo", "resolucion_problemas",
             "adaptabilidad", "orientacion_cliente", "iniciativa", "responsabilidad",
             "gestion_tiempo", "creatividad", "tolerancia_estres", "negociacion",
             "aprendizaje_continuo", "orientacion_resultados", "pensamiento_critico"]
    
    scores = {c: random.randint(65, 95) for c in comps}
    promedio = sum(scores.values()) / len(scores)
    
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    
    return {
        "competencias": scores,
        "promedio_general": round(promedio, 1),
        "fortalezas": sorted_scores[:3],
        "areas_mejora": sorted_scores[-3:]
    }

# ============================================
# 🚀 POBLACIÓN
# ============================================

def populate_final():
    """Población adaptada a tu esquema exacto"""
    
    print("="*60, flush=True)
    print("🎯 POBLACIÓN DE DATOS", flush=True)
    print("="*60 + "\n", flush=True)
    
    # 1. Obtener user_id para created_by
    print("👤 Obteniendo usuario...", flush=True)
    try:
        users = supabase.table("users").select("id, email").limit(1).execute()
        if not users.data:
            print("❌ No hay usuarios. Regístrate primero.", flush=True)
            return False
        
        user_id = users.data[0]["id"]
        user_email = users.data[0]["email"]
        print(f"✅ Usuario: {user_email}\n", flush=True)
    except Exception as e:
        print(f"❌ Error: {str(e)}", flush=True)
        return False
    
    # 2. Insertar candidatos con created_by
    print("📋 Insertando candidatos...", flush=True)
    candidatos_insertados = []
    
    for cand in CANDIDATOS_DEMO:
        try:
            candidato_data = cand.copy()
            candidato_data['created_by'] = user_id  # ✅ CLAVE: usar created_by
            candidato_data['created_at'] = datetime.now().isoformat()
            
            result = supabase.table("candidates").insert(candidato_data).execute()
            if result.data:
                candidatos_insertados.append(result.data[0])
                print(f"  ✓ {cand['full_name']}", flush=True)
        except Exception as e:
            error_str = str(e).lower()
            if 'duplicate' in error_str or 'unique' in error_str:
                print(f"  ⊙ {cand['full_name']} (ya existe)", flush=True)
            else:
                print(f"  ✗ {cand['full_name']}: {str(e)[:60]}", flush=True)
    
    print(f"\n✅ {len(candidatos_insertados)} candidatos nuevos\n", flush=True)
    
    # Si no hay nuevos, usar existentes
    if len(candidatos_insertados) == 0:
        print("📥 Usando candidatos existentes...", flush=True)
        try:
            result = supabase.table("candidates").select("*").eq("created_by", user_id).limit(10).execute()
            candidatos_insertados = result.data[:5]
            print(f"✅ {len(candidatos_insertados)} candidatos existentes\n", flush=True)
        except Exception as e:
            print(f"❌ Error: {str(e)}", flush=True)
            return False
    
    if not candidatos_insertados:
        print("❌ No hay candidatos disponibles", flush=True)
        return False
    
    # 3. Insertar entrevistas
    print("💬 Insertando entrevistas...\n", flush=True)
    entrevistas_insertadas = 0
    evaluaciones_insertadas = 0
    
    for i, candidato in enumerate(candidatos_insertados):
        print(f"  📝 {candidato['full_name']}...", flush=True)
        
        # Fechas
        dias_atras = random.randint(1, 60)
        fecha_creacion = datetime.now() - timedelta(days=dias_atras)
        fecha_inicio = fecha_creacion + timedelta(minutes=random.randint(5, 30))
        duracion = random.randint(20, 45)
        fecha_fin = fecha_inicio + timedelta(minutes=duracion)
        
        # 80% completadas
        status = "completed" if random.random() < 0.8 else "in_progress"
        tipo = random.choice(["technical", "behavioral", "mixed"])
        
        # ✅ CONSTRUIR DATOS SOLO CON COLUMNAS QUE EXISTEN
        entrevista_data = {
            "user_id": user_id,
            "candidate_id": candidato["id"],
            "candidate_name": candidato["full_name"],
            "title": f"Entrevista {PUESTOS[i % len(PUESTOS)]}",
            "description": f"Entrevista para {PUESTOS[i % len(PUESTOS)]}",
            "interview_type": tipo,
            "status": status,
            "position_applied": PUESTOS[i % len(PUESTOS)],
            "estimated_duration": random.choice([30, 45, 60]),
            "created_at": fecha_creacion.isoformat(),
            "started_at": fecha_inicio.isoformat(),
        }
        
        if status == "completed":
            entrevista_data["completed_at"] = fecha_fin.isoformat()
            entrevista_data["actual_duration"] = duracion
            entrevista_data["questions_count"] = random.randint(8, 15)
            entrevista_data["finish_reason"] = "completed"
        
        try:
            result = supabase.table("interviews").insert(entrevista_data).execute()
            if result.data:
                interview_id = result.data[0]["id"]
                entrevistas_insertadas += 1
                print(f"    ✓ Entrevista ({status})", flush=True)
                
                # Agregar mensajes
                if status == "completed":
                    print(f"    💭 Agregando conversación...", flush=True)
                    for msg in CONVERSACIONES:
                        msg_data = {
                            "interview_id": interview_id,
                            "role": msg["role"],
                            "content": msg["content"],
                            "created_at": fecha_inicio.isoformat()
                        }
                        try:
                            supabase.table("interview_messages").insert(msg_data).execute()
                        except:
                            pass
                    
                    # Agregar evaluación MONET
                    print(f"    📊 Generando evaluación...", flush=True)
                    monet = generar_competencias_monet()
                    
                    eval_data = {
                        "interview_id": interview_id,
                        "competencias": monet["competencias"],
                        "promedio_general": monet["promedio_general"],
                        "recomendacion": "Contratar" if monet["promedio_general"] >= 75 else "Revisar",
                        "fortalezas": [f[0] for f in monet["fortalezas"]],
                        "areas_mejora": [a[0] for a in monet["areas_mejora"]],
                        "created_at": fecha_fin.isoformat()
                    }
                    
                    try:
                        supabase.table("evaluations").insert(eval_data).execute()
                        evaluaciones_insertadas += 1
                        print(f"    → Score MONET: {monet['promedio_general']:.1f}/100", flush=True)
                    except Exception as e:
                        print(f"    ⚠ Evaluación no guardada: {str(e)[:50]}", flush=True)
                
        except Exception as e:
            print(f"    ✗ Error: {str(e)[:80]}", flush=True)
        
        print("", flush=True)
    
    # Resumen
    print("="*60, flush=True)
    print("🎉 PROCESO COMPLETADO", flush=True)
    print("="*60, flush=True)
    print(f"📊 Resultados:", flush=True)
    print(f"  • Candidatos: {len(candidatos_insertados)}", flush=True)
    print(f"  • Entrevistas: {entrevistas_insertadas}", flush=True)
    print(f"  • Evaluaciones: {evaluaciones_insertadas}", flush=True)
    
    if evaluaciones_insertadas > 0:
        print(f"\n✅ ¡Datos insertados exitosamente!", flush=True)
        print(f"💡 Recarga tu dashboard (Ctrl + Shift + R)", flush=True)
    else:
        print(f"\n⚠️ No se insertaron evaluaciones", flush=True)
        print(f"   Los gráficos podrían seguir vacíos", flush=True)
    
    print("="*60 + "\n", flush=True)
    
    return entrevistas_insertadas > 0

if __name__ == "__main__":
    try:
        success = populate_final()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Cancelado", flush=True)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}", flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)