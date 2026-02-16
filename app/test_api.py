"""
Script de prueba para verificar que todos los endpoints de Calisto IA funcionen correctamente
"""

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:8000"
TEST_EMAIL = f"test_{datetime.now().timestamp()}@calisto.ai"
TEST_PASSWORD = "test123456"
TEST_NAME = "Usuario de Prueba Automatizado"

# Token global para pruebas
auth_token = None
interview_id = None


def print_result(test_name: str, success: bool, message: str = ""):
    """Imprimir resultado de prueba con formato"""
    emoji = "✅" if success else "❌"
    print(f"{emoji} {test_name}")
    if message:
        print(f"   {message}")
    print()


def test_health_check():
    """Verificar que el servidor esté funcionando"""
    print("🔍 Probando endpoint de salud...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            db_status = data.get("database", {}).get("connection_status")
            if db_status == "connected":
                print_result("Health Check", True, f"Estado: {data['status']}, BD: {db_status}")
                return True
            else:
                print_result("Health Check", False, f"Base de datos no conectada: {db_status}")
                return False
        else:
            print_result("Health Check", False, f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_result("Health Check", False, f"Error: {str(e)}")
        return False


def test_register():
    """Probar registro de usuario"""
    print("🔍 Probando registro de usuario...")
    try:
        response = requests.post(
            f"{BASE_URL}/register",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
                "full_name": TEST_NAME
            }
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Registro de Usuario", True, f"Usuario creado: {data['data']['email']}")
            return True
        else:
            print_result("Registro de Usuario", False, f"Status: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print_result("Registro de Usuario", False, f"Error: {str(e)}")
        return False


def test_login():
    """Probar inicio de sesión"""
    global auth_token
    print("🔍 Probando inicio de sesión...")
    try:
        response = requests.post(
            f"{BASE_URL}/login",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD
            }
        )
        if response.status_code == 200:
            data = response.json()
            auth_token = data["access_token"]
            print_result("Inicio de Sesión", True, f"Token obtenido (válido por {data['expires_in']}s)")
            return True
        else:
            print_result("Inicio de Sesión", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Inicio de Sesión", False, f"Error: {str(e)}")
        return False


def test_get_profile():
    """Probar obtención de perfil"""
    print("🔍 Probando obtención de perfil...")
    try:
        response = requests.get(
            f"{BASE_URL}/me",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Obtener Perfil", True, f"Usuario: {data['full_name']}")
            return True
        else:
            print_result("Obtener Perfil", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Obtener Perfil", False, f"Error: {str(e)}")
        return False


def test_create_interview():
    """Probar creación de entrevista"""
    global interview_id
    print("🔍 Probando creación de entrevista...")
    try:
        response = requests.post(
            f"{BASE_URL}/interviews",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "title": "Entrevista de Prueba Automatizada",
                "description": "Esta es una entrevista creada por el script de prueba",
                "interview_type": "mixed",
                "estimated_duration": 30
            }
        )
        if response.status_code == 200:
            data = response.json()
            interview_id = data["id"]
            print_result("Crear Entrevista", True, f"ID: {interview_id}, Estado: {data['status']}")
            return True
        else:
            print_result("Crear Entrevista", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Crear Entrevista", False, f"Error: {str(e)}")
        return False


def test_get_interviews():
    """Probar listado de entrevistas"""
    print("🔍 Probando listado de entrevistas...")
    try:
        response = requests.get(
            f"{BASE_URL}/interviews?page=1&limit=10",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Listar Entrevistas", True, f"Total: {data['total']}, Página: {data['page']}")
            return True
        else:
            print_result("Listar Entrevistas", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Listar Entrevistas", False, f"Error: {str(e)}")
        return False


def test_get_interview_detail():
    """Probar obtención de detalle de entrevista"""
    print("🔍 Probando detalle de entrevista...")
    try:
        response = requests.get(
            f"{BASE_URL}/interviews/{interview_id}",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Detalle de Entrevista", True, f"Título: {data['title']}")
            return True
        else:
            print_result("Detalle de Entrevista", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Detalle de Entrevista", False, f"Error: {str(e)}")
        return False


def test_start_interview():
    """Probar inicio de entrevista"""
    print("🔍 Probando inicio de entrevista...")
    try:
        response = requests.post(
            f"{BASE_URL}/interviews/{interview_id}/start",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "message": "Listo para comenzar"
            }
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Iniciar Entrevista", True, f"Estado: {data['status']}, Preguntas: {data['questions_count']}")
            return True
        else:
            print_result("Iniciar Entrevista", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Iniciar Entrevista", False, f"Error: {str(e)}")
        return False


def test_finish_interview():
    """Probar finalización de entrevista"""
    print("🔍 Probando finalización de entrevista...")
    try:
        response = requests.post(
            f"{BASE_URL}/interviews/{interview_id}/finish",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "reason": "Entrevista completada exitosamente",
                "feedback": "Todo funcionó correctamente"
            }
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Finalizar Entrevista", True, f"Estado: {data['status']}, Duración: {data.get('actual_duration', 'N/A')} min")
            return True
        else:
            print_result("Finalizar Entrevista", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Finalizar Entrevista", False, f"Error: {str(e)}")
        return False


def test_get_stats():
    """Probar obtención de estadísticas"""
    print("🔍 Probando estadísticas de entrevistas...")
    try:
        response = requests.get(
            f"{BASE_URL}/interviews/stats/summary",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        if response.status_code == 200:
            data = response.json()
            stats = data["stats"]
            print_result("Estadísticas", True, f"Total: {stats['total_interviews']}, Completadas: {stats['completed']}")
            return True
        else:
            print_result("Estadísticas", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Estadísticas", False, f"Error: {str(e)}")
        return False


def test_user_stats():
    """Probar estadísticas de usuarios"""
    print("🔍 Probando estadísticas de usuarios...")
    try:
        response = requests.get(
            f"{BASE_URL}/users/stats",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        if response.status_code == 200:
            data = response.json()
            print_result("Estadísticas de Usuarios", True, f"Total: {data['total_users']}, Activos: {data['active_users']}")
            return True
        else:
            print_result("Estadísticas de Usuarios", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("Estadísticas de Usuarios", False, f"Error: {str(e)}")
        return False


def run_all_tests():
    """Ejecutar todas las pruebas"""
    print("\n" + "="*60)
    print("🧪 CALISTO IA - SUITE DE PRUEBAS AUTOMATIZADAS")
    print("="*60 + "\n")
    
    results = []
    
    # Pruebas sin autenticación
    results.append(("Health Check", test_health_check()))
    results.append(("Registro", test_register()))
    results.append(("Login", test_login()))
    
    if not auth_token:
        print("\n❌ No se pudo obtener token de autenticación. Deteniendo pruebas.")
        return
    
    # Pruebas con autenticación
    results.append(("Perfil", test_get_profile()))
    results.append(("Crear Entrevista", test_create_interview()))
    results.append(("Listar Entrevistas", test_get_interviews()))
    results.append(("Detalle Entrevista", test_get_interview_detail()))
    results.append(("Iniciar Entrevista", test_start_interview()))
    results.append(("Finalizar Entrevista", test_finish_interview()))
    results.append(("Estadísticas Entrevistas", test_get_stats()))
    results.append(("Estadísticas Usuarios", test_user_stats()))
    
    # Resumen final
    print("\n" + "="*60)
    print("📊 RESUMEN DE PRUEBAS")
    print("="*60 + "\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        emoji = "✅" if result else "❌"
        print(f"{emoji} {test_name}")
    
    print(f"\n{'='*60}")
    print(f"Total: {passed}/{total} pruebas pasadas ({(passed/total)*100:.1f}%)")
    print(f"{'='*60}\n")
    
    if passed == total:
        print("🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
        print("✅ El sistema está funcionando correctamente")
    else:
        print(f"⚠️  {total - passed} prueba(s) fallaron")
        print("Revisa los errores arriba para más detalles")
    
    print()


if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pruebas interrumpidas por el usuario")
    except Exception as e:
        print(f"\n\n❌ Error fatal: {str(e)}")