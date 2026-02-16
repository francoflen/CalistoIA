"""
🔍 VERIFICACIÓN RÁPIDA DE DATOS EN BASE DE DATOS
===============================================
VERSIÓN CORREGIDA - Usa nombres correctos de tablas

EJECUCIÓN:
    python check_data.py
"""

import os
import sys
from dotenv import load_dotenv

try:
    from supabase import create_client
except ImportError:
    print("❌ Instala supabase: pip install supabase")
    sys.exit(1)

# Cargar configuración
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("❌ Variables de entorno no configuradas")
    sys.exit(1)

try:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    print(f"❌ Error de conexión: {str(e)}")
    sys.exit(1)

print("\n" + "="*60)
print("🔍 VERIFICACIÓN DE DATOS - CALISTO IA")
print("="*60 + "\n")

try:
    # Contar registros en cada tabla
    print("Consultando base de datos...\n")
    
    users = supabase.table("users").select("id").execute()
    print(f"👤 Usuarios: {len(users.data)}")
    
    candidates = supabase.table("candidates").select("id").execute()
    print(f"📋 Candidatos: {len(candidates.data)}")
    
    interviews = supabase.table("interviews").select("id, status").execute()
    print(f"💬 Entrevistas: {len(interviews.data)}")
    
    # Desglose de entrevistas por estado
    if interviews.data:
        created = len([i for i in interviews.data if i.get('status') == 'created'])
        in_progress = len([i for i in interviews.data if i.get('status') == 'in_progress'])
        completed = len([i for i in interviews.data if i.get('status') == 'completed'])
        
        print(f"  ├─ Creadas: {created}")
        print(f"  ├─ En Progreso: {in_progress}")
        print(f"  └─ Completadas: {completed}")
    
    messages = supabase.table("interview_messages").select("id").execute()
    print(f"💭 Mensajes: {len(messages.data)}")
    
    # Intentar con el nombre correcto de la tabla
    try:
        evaluations = supabase.table("evaluations").select("id").execute()
        print(f"📊 Evaluaciones: {len(evaluations.data)}")
    except:
        try:
            evaluations = supabase.table("monet_evaluations").select("id").execute()
            print(f"📊 Evaluaciones MONET: {len(evaluations.data)}")
        except:
            print(f"📊 Evaluaciones: 0 (tabla no encontrada)")
    
    print("\n" + "="*60)
    
    # Recomendación
    total_entrevistas = len(interviews.data)
    completadas = len([i for i in interviews.data if i.get('status') == 'completed'])
    
    if total_entrevistas < 5:
        print("⚠️ RECOMENDACIÓN: Pocos datos para una demo profesional")
        print("   Ejecuta: python populate_demo_data_CORREGIDO.py")
    elif completadas < 3:
        print("⚠️ RECOMENDACIÓN: Pocas entrevistas completadas")
        print("   Ejecuta: python populate_demo_data_CORREGIDO.py")
    else:
        print("✅ Tienes suficientes datos para la demo")
        print(f"   {total_entrevistas} entrevistas ({completadas} completadas)")
    
    print("="*60 + "\n")
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)