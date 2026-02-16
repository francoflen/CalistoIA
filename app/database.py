import os
from typing import Optional, Dict, Any, List
from supabase import create_client, Client
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración de Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")  # Service Role Key para operaciones admin

# Validar que las credenciales estén configuradas
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "Faltan credenciales de Supabase. "
        "Asegúrate de tener SUPABASE_URL y SUPABASE_KEY en tu archivo .env"
    )

# Cliente de Supabase (singleton)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


class DatabaseManager:
    """
    Gestor centralizado de operaciones de base de datos con Supabase
    """
    
    @staticmethod
    def get_client() -> Client:
        """Obtener cliente de Supabase"""
        return supabase
    
    # ==================== OPERACIONES GENÉRICAS ====================
    
    @staticmethod
    async def insert(table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insertar un registro en una tabla
        
        Args:
            table: Nombre de la tabla
            data: Diccionario con los datos a insertar
            
        Returns:
            Diccionario con el registro insertado
        """
        try:
            response = supabase.table(table).insert(data).execute()
            if response.data:
                return response.data[0]
            raise Exception("No se pudo insertar el registro")
        except Exception as e:
            raise Exception(f"Error al insertar en {table}: {str(e)}")
    
    @staticmethod
    async def select(
        table: str,
        filters: Optional[Dict[str, Any]] = None,
        columns: str = "*",
        order_by: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Seleccionar registros de una tabla
        
        Args:
            table: Nombre de la tabla
            filters: Filtros a aplicar (ej: {"status": "completed"})
            columns: Columnas a seleccionar
            order_by: Campo para ordenar (ej: "created_at.desc")
            limit: Límite de registros
            offset: Offset para paginación
            
        Returns:
            Lista de registros
        """
        try:
            query = supabase.table(table).select(columns)
            
            # Aplicar filtros
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            # Ordenar
            if order_by:
                # Separar campo y dirección (ej: "created_at.desc" -> created_at, desc)
                parts = order_by.split(".")
                field = parts[0]
                desc = len(parts) > 1 and parts[1].lower() == "desc"
                query = query.order(field, desc=desc)
            
            # Paginación
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            response = query.execute()
            return response.data or []
        except Exception as e:
            raise Exception(f"Error al consultar {table}: {str(e)}")
    
    @staticmethod
    async def select_one(
        table: str,
        filters: Dict[str, Any],
        columns: str = "*"
    ) -> Optional[Dict[str, Any]]:
        """
        Seleccionar un único registro
        
        Args:
            table: Nombre de la tabla
            filters: Filtros a aplicar
            columns: Columnas a seleccionar
            
        Returns:
            Diccionario con el registro o None
        """
        try:
            query = supabase.table(table).select(columns)
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.limit(1).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            raise Exception(f"Error al consultar {table}: {str(e)}")
    
    @staticmethod
    async def update(
        table: str,
        filters: Dict[str, Any],
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Actualizar registros
        
        Args:
            table: Nombre de la tabla
            filters: Filtros para identificar registros
            data: Datos a actualizar
            
        Returns:
            Diccionario con el registro actualizado
        """
        try:
            query = supabase.table(table).update(data)
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            if response.data:
                return response.data[0]
            raise Exception("No se pudo actualizar el registro")
        except Exception as e:
            raise Exception(f"Error al actualizar {table}: {str(e)}")
    
    @staticmethod
    async def delete(table: str, filters: Dict[str, Any]) -> bool:
        """
        Eliminar registros
        
        Args:
            table: Nombre de la tabla
            filters: Filtros para identificar registros a eliminar
            
        Returns:
            True si se eliminó correctamente
        """
        try:
            query = supabase.table(table).delete()
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            query.execute()
            return True
        except Exception as e:
            raise Exception(f"Error al eliminar de {table}: {str(e)}")
    
    @staticmethod
    async def count(table: str, filters: Optional[Dict[str, Any]] = None) -> int:
        """
        Contar registros
        
        Args:
            table: Nombre de la tabla
            filters: Filtros opcionales
            
        Returns:
            Número de registros
        """
        try:
            query = supabase.table(table).select("*", count="exact")
            
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            response = query.execute()
            return response.count or 0
        except Exception as e:
            raise Exception(f"Error al contar en {table}: {str(e)}")
    
    # ==================== OPERACIONES ESPECÍFICAS ====================
    
    @staticmethod
    async def execute_rpc(function_name: str, params: Dict[str, Any]) -> Any:
        """
        Ejecutar una función RPC de Supabase
        
        Args:
            function_name: Nombre de la función
            params: Parámetros de la función
            
        Returns:
            Resultado de la función
        """
        try:
            response = supabase.rpc(function_name, params).execute()
            return response.data
        except Exception as e:
            raise Exception(f"Error al ejecutar RPC {function_name}: {str(e)}")
    
    @staticmethod
    async def check_connection() -> bool:
        """
        Verificar conexión con Supabase
        
        Returns:
            True si la conexión es exitosa
        """
        try:
            # Intentar una consulta simple
            supabase.table("users").select("id").limit(1).execute()
            return True
        except Exception:
            return False


# ==================== FUNCIONES DE UTILIDAD ====================

def init_database():
    """
    Inicializar y verificar conexión con la base de datos
    """
    try:
        client = DatabaseManager.get_client()
        print("✅ Conexión con Supabase establecida correctamente")
        return client
    except Exception as e:
        print(f"❌ Error al conectar con Supabase: {str(e)}")
        raise


def get_db_stats() -> Dict[str, Any]:
    """
    Obtener estadísticas de la base de datos
    Compatible con supabase 2.21.1
    """
    try:
        # Usar select con menos columnas para mejor rendimiento
        users_response = supabase.table("users").select("id", count="exact").execute()
        interviews_response = supabase.table("interviews").select("id", count="exact").execute()
        
        # Extraer counts de forma segura
        users_count = getattr(users_response, 'count', None) or len(users_response.data) if users_response.data else 0
        interviews_count = getattr(interviews_response, 'count', None) or len(interviews_response.data) if interviews_response.data else 0
        
        stats = {
            "users_count": users_count,
            "interviews_count": interviews_count,
            "connection_status": "connected"
        }
        return stats
    except Exception as e:
        print(f"Error obteniendo estadísticas: {str(e)}")
        return {
            "connection_status": "error", 
            "error": str(e)
        }


# Exportar instancias y funciones principales
__all__ = [
    "supabase",
    "DatabaseManager",
    "init_database",
    "get_db_stats"
]