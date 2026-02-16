from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from dotenv import load_dotenv

from .database import DatabaseManager, supabase

# Cargar variables de entorno
load_dotenv()

# Configuración de seguridad
SECRET_KEY = os.getenv("SECRET_KEY", "tu-clave-super-secreta-cambiar-en-produccion")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Configurar hashing de contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Configurar bearer token
security = HTTPBearer()


class AuthManager:
    """
    Gestor de autenticación con Supabase
    """
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hashear contraseña usando bcrypt"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña contra hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """
        Crear token JWT
        
        Args:
            data: Datos a codificar en el token
            expires_delta: Tiempo de expiración personalizado
            
        Returns:
            Token JWT codificado
        """
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[str]:
        """
        Verificar y decodificar token JWT
        
        Args:
            token: Token JWT a verificar
            
        Returns:
            Email del usuario o None si el token es inválido
        """
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            email: str = payload.get("sub")
            if email is None:
                return None
            return email
        except JWTError:
            return None
    
    @staticmethod
    async def register_user(email: str, password: str, full_name: str) -> Dict[str, Any]:
        """
        Registrar nuevo usuario en Supabase
        
        Args:
            email: Email del usuario
            password: Contraseña en texto plano
            full_name: Nombre completo
            
        Returns:
            Datos del usuario registrado (sin contraseña)
            
        Raises:
            HTTPException: Si el usuario ya existe
        """
        try:
            # Verificar si el usuario ya existe
            existing_user = await DatabaseManager.select_one(
                "users",
                {"email": email.lower()}
            )
            
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El usuario ya existe"
                )
            
            # Crear nuevo usuario
            hashed_password = AuthManager.hash_password(password)
            
            user_data = {
                "email": email.lower(),
                "full_name": full_name.strip(),
                "hashed_password": hashed_password,
                "is_active": True
            }
            
            # Insertar en Supabase
            user = await DatabaseManager.insert("users", user_data)
            
            # Retornar datos del usuario (sin contraseña)
            return {
                "id": user["id"],
                "email": user["email"],
                "full_name": user["full_name"],
                "created_at": user["created_at"],
                "is_active": user["is_active"]
            }
        
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al registrar usuario: {str(e)}"
            )
    
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Autenticar usuario verificando credenciales
        
        Args:
            email: Email del usuario
            password: Contraseña en texto plano
            
        Returns:
            Datos del usuario si las credenciales son correctas, None si no
        """
        try:
            # Buscar usuario por email
            user = await DatabaseManager.select_one(
                "users",
                {"email": email.lower()}
            )
            
            if not user:
                return None
            
            # Verificar contraseña
            if not AuthManager.verify_password(password, user["hashed_password"]):
                return None
            
            return user
        
        except Exception as e:
            print(f"Error en autenticación: {str(e)}")
            return None
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
        """
        Obtener usuario por email
        
        Args:
            email: Email del usuario
            
        Returns:
            Datos del usuario o None si no existe
        """
        try:
            user = await DatabaseManager.select_one(
                "users",
                {"email": email.lower()}
            )
            return user
        except Exception as e:
            print(f"Error al buscar usuario: {str(e)}")
            return None
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtener usuario por ID
        
        Args:
            user_id: ID del usuario (UUID)
            
        Returns:
            Datos del usuario o None si no existe
        """
        try:
            user = await DatabaseManager.select_one(
                "users",
                {"id": user_id}
            )
            return user
        except Exception as e:
            print(f"Error al buscar usuario: {str(e)}")
            return None
    
    @staticmethod
    async def update_user(user_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualizar datos de usuario
        
        Args:
            user_id: ID del usuario
            update_data: Datos a actualizar
            
        Returns:
            Usuario actualizado
        """
        try:
            # No permitir actualizar email o id
            forbidden_fields = ["id", "email", "hashed_password", "created_at"]
            for field in forbidden_fields:
                if field in update_data:
                    del update_data[field]
            
            user = await DatabaseManager.update(
                "users",
                {"id": user_id},
                update_data
            )
            
            return user
        
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al actualizar usuario: {str(e)}"
            )
    
    @staticmethod
    async def change_password(user_id: str, old_password: str, new_password: str) -> bool:
        """
        Cambiar contraseña de usuario
        
        Args:
            user_id: ID del usuario
            old_password: Contraseña actual
            new_password: Nueva contraseña
            
        Returns:
            True si se cambió exitosamente
        """
        try:
            # Obtener usuario
            user = await AuthManager.get_user_by_id(user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuario no encontrado"
                )
            
            # Verificar contraseña actual
            if not AuthManager.verify_password(old_password, user["hashed_password"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Contraseña actual incorrecta"
                )
            
            # Hashear nueva contraseña
            new_hashed = AuthManager.hash_password(new_password)
            
            # Actualizar en base de datos
            await DatabaseManager.update(
                "users",
                {"id": user_id},
                {"hashed_password": new_hashed}
            )
            
            return True
        
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al cambiar contraseña: {str(e)}"
            )


# ==================== DEPENDENCIAS PARA FASTAPI ====================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """
    Dependencia para obtener usuario actual desde el token JWT
    
    Args:
        credentials: Credenciales del header Authorization
        
    Returns:
        Datos del usuario actual
        
    Raises:
        HTTPException: Si el token es inválido o el usuario no existe
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        token = credentials.credentials
        email = AuthManager.verify_token(token)
        if email is None:
            raise credentials_exception
    except:
        raise credentials_exception
    
    user = await AuthManager.get_user_by_email(email)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(
    current_user: dict = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Dependencia para obtener usuario activo
    
    Args:
        current_user: Usuario actual del token
        
    Returns:
        Usuario activo
        
    Raises:
        HTTPException: Si el usuario está inactivo
    """
    if not current_user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo"
        )
    return current_user


# ==================== FUNCIONES DE UTILIDAD ====================

async def get_all_users_count() -> int:
    """Obtener número total de usuarios"""
    try:
        return await DatabaseManager.count("users")
    except Exception:
        return 0


async def get_active_users_count() -> int:
    """Obtener número de usuarios activos"""
    try:
        return await DatabaseManager.count("users", {"is_active": True})
    except Exception:
        return 0