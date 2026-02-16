# Guía de Integración Backend-Frontend

## 📋 Tabla de Contenidos

1. [Configuración Inicial](#configuración-inicial)
2. [Estructura de Endpoints](#estructura-de-endpoints)
3. [Formato de Datos](#formato-de-datos)
4. [Configuración CORS](#configuración-cors)
5. [Autenticación JWT](#autenticación-jwt)
6. [Manejo de Audio](#manejo-de-audio)
7. [Ejemplos de Respuestas](#ejemplos-de-respuestas)

---

## 🔧 Configuración Inicial

### Frontend

1. Configura la URL del backend en `.env`:
```bash
VITE_API_URL=http://localhost:8000
```

2. El frontend enviará todas las peticiones con el prefijo `/api` que será redirigido al backend.

### Backend FastAPI

Asegúrate de que tu backend tenga CORS configurado:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🌐 Estructura de Endpoints

### 1. Autenticación

#### POST `/api/auth/login`
**Request:**
```json
{
  "email": "usuario@ejemplo.com",
  "password": "contraseña"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "usuario@ejemplo.com",
    "nombre": "Usuario Demo"
  }
}
```

#### GET `/api/auth/verify`
**Headers:** `Authorization: Bearer {token}`

**Response:**
```json
{
  "valid": true,
  "user": { ... }
}
```

---

### 2. Entrevistas

#### POST `/api/entrevistas/crear`
**Request:**
```json
{
  "candidato": {
    "nombre": "Juan",
    "apellido": "Pérez",
    "email": "juan.perez@email.com",
    "telefono": "+56912345678"
  },
  "perfil_id": 1,
  "notas": "Notas adicionales opcionales"
}
```

**Response:**
```json
{
  "sesion_id": "abc123def456",
  "candidato_id": 42,
  "perfil": {
    "id": 1,
    "nombre": "Desarrollador Senior"
  },
  "created_at": "2025-10-16T10:30:00Z"
}
```

#### POST `/api/entrevistas/{sesion_id}/iniciar`
**Response:**
```json
{
  "sesion_id": "abc123def456",
  "iniciada": true,
  "duracion_estimada": 30,
  "preguntas_totales": 15,
  "timestamp": "2025-10-16T10:30:00Z"
}
```

#### POST `/api/entrevistas/audio`
**Content-Type:** `multipart/form-data`

**Form Data:**
- `audio`: archivo de audio (WAV/MP3)
- `sesion_id`: ID de la sesión

**Response:**
```json
{
  "transcripcion": "Mi experiencia en desarrollo de software...",
  "duracion": 45.2,
  "procesado": true,
  "siguiente_pregunta": true
}
```

#### GET `/api/entrevistas/{sesion_id}/pregunta`
**Response:**
```json
{
  "pregunta": "¿Puedes describir tu experiencia en trabajo en equipo?",
  "numero_pregunta": 5,
  "competencia": "Trabajo en Equipo",
  "finalizada": false
}
```

O si la entrevista terminó:
```json
{
  "pregunta": null,
  "finalizada": true,
  "mensaje": "Entrevista completada exitosamente"
}
```

#### POST `/api/entrevistas/{sesion_id}/finalizar`
**Response:**
```json
{
  "sesion_id": "abc123def456",
  "finalizada": true,
  "duracion_total": 1850,
  "preguntas_respondidas": 15,
  "timestamp": "2025-10-16T11:00:00Z"
}
```

---

### 3. Análisis

#### GET `/api/analisis/{sesion_id}/prosodico`
**Response:**
```json
{
  "sesion_id": "abc123def456",
  "metricas": {
    "nerviosismo": 25,
    "confianza": 85,
    "fluidez": 88,
    "energia": 82,
    "pitch_medio": 180.5,
    "velocidad_palabras_min": 145
  }
}
```

#### GET `/api/analisis/{sesion_id}/monet`
**Response:**
```json
{
  "sesion_id": "abc123def456",
  "score_global": 85,
  "competencias": [
    {
      "nombre": "Comunicación",
      "score": 90,
      "nivel": "Avanzado",
      "peso": 0.15
    },
    {
      "nombre": "Liderazgo",
      "score": 78,
      "nivel": "Intermedio",
      "peso": 0.10
    }
    // ... más competencias
  ]
}
```

#### GET `/api/analisis/{sesion_id}/completo`
**Response:**
```json
{
  "sesion_id": "abc123def456",
  "candidato": {
    "id": 42,
    "nombre": "Juan Pérez",
    "email": "juan.perez@email.com",
    "puesto": "Desarrollador Senior"
  },
  "score_global": 85,
  "competencias": [ ... ],
  "prosodico": { ... },
  "fortalezas": [
    "Comunicación clara y efectiva",
    "Resolución de problemas analítica"
  ],
  "areas_mejora": [
    "Desarrollo de habilidades de liderazgo"
  ],
  "recomendaciones": [
    "Candidato muestra excelente capacidad...",
    "Recomendado para la posición con alta probabilidad..."
  ],
  "fecha_entrevista": "2025-10-16T10:30:00Z"
}
```

---

### 4. Reportes

#### GET `/api/reportes/{sesion_id}/individual?formato=pdf`
**Query Params:**
- `formato`: `pdf`, `xlsx`, `json`, `csv`

**Response:** Binary file (PDF/Excel) o JSON según formato

#### POST `/api/reportes/comparativo`
**Request:**
```json
{
  "sesiones": ["abc123", "def456", "ghi789"],
  "formato": "pdf"
}
```

**Response:** Binary file con reporte comparativo

---

### 5. Perfiles de Puesto

#### GET `/api/perfiles`
**Response:**
```json
[
  {
    "id": 1,
    "nombre": "Desarrollador Senior",
    "descripcion": "Profesional con experiencia...",
    "competencias": [
      {
        "nombre": "Resolución de Problemas",
        "peso": 0.20,
        "nivel_minimo": "Avanzado"
      }
    ],
    "activo": true,
    "created_at": "2025-10-01T00:00:00Z"
  }
]
```

#### GET `/api/perfiles/{perfil_id}`
**Response:** Objeto individual de perfil

#### POST `/api/perfiles`
**Request:**
```json
{
  "nombre": "Product Manager",
  "descripcion": "Gestión de productos digitales",
  "competencias": [
    {
      "nombre": "Liderazgo",
      "peso": 0.25,
      "nivel_minimo": "Avanzado"
    }
  ]
}
```

**Response:** Perfil creado con ID

#### PUT `/api/perfiles/{perfil_id}`
**Request:** Igual que POST

**Response:** Perfil actualizado

#### DELETE `/api/perfiles/{perfil_id}`
**Response:**
```json
{
  "deleted": true,
  "perfil_id": 1
}
```

---

### 6. Candidatos

#### GET `/api/candidatos?limit=10&offset=0`
**Query Params:**
- `limit`: Número de resultados (default: 10)
- `offset`: Paginación (default: 0)
- `estado`: Filtro por estado (opcional)

**Response:**
```json
{
  "total": 45,
  "candidatos": [
    {
      "id": 42,
      "nombre": "Juan Pérez",
      "email": "juan.perez@email.com",
      "telefono": "+56912345678",
      "fecha_registro": "2025-10-01T00:00:00Z",
      "entrevistas": 2,
      "ultima_entrevista": {
        "sesion_id": "abc123",
        "fecha": "2025-10-15T10:30:00Z",
        "score": 85,
        "estado": "completada"
      }
    }
  ]
}
```

#### GET `/api/candidatos/{candidato_id}`
**Response:** Objeto individual de candidato con todas sus entrevistas

#### GET `/api/candidatos/{candidato_id}/historial`
**Response:**
```json
{
  "candidato_id": 42,
  "entrevistas": [
    {
      "sesion_id": "abc123",
      "puesto": "Desarrollador Senior",
      "fecha": "2025-10-15T10:30:00Z",
      "score": 85,
      "estado": "completada"
    }
  ]
}
```

---

## 🔒 Autenticación JWT

### Flujo de Autenticación

1. **Login:** El frontend envía credenciales a `/api/auth/login`
2. **Token:** El backend responde con un JWT token
3. **Storage:** El frontend guarda el token en `localStorage`
4. **Headers:** Todas las peticiones incluyen: `Authorization: Bearer {token}`
5. **Renovación:** El interceptor de Axios renueva automáticamente tokens expirados
6. **Logout:** Al cerrar sesión, se elimina el token del localStorage

### Interceptor de Axios (ya implementado)

```javascript
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  }
);
```

---

## 🎤 Manejo de Audio

### Formato de Audio Esperado

- **Formato:** WAV o MP3
- **Sample Rate:** 16kHz (mínimo)
- **Channels:** Mono (1 canal)
- **Bit Depth:** 16-bit
- **Encoding:** PCM

### Proceso de Captura (Frontend)

```javascript
// Ya implementado en EntrevistaActiva.jsx
const stream = await navigator.mediaDevices.getUserMedia({ 
  audio: {
    channelCount: 1,
    sampleRate: 16000,
    echoCancellation: true,
    noiseSuppression: true
  }
});

const mediaRecorder = new MediaRecorder(stream, {
  mimeType: 'audio/webm'
});
```

### Envío al Backend

```javascript
const formData = new FormData();
formData.append('audio', audioBlob, 'respuesta.wav');
formData.append('sesion_id', sesionId);

await api.post('/api/entrevistas/audio', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
});
```

---

## 🔧 Configuración CORS en FastAPI

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        # Agregar dominios de producción aquí
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],  # Para descargas de archivos
)
```

---

## ⚠️ Códigos de Error Comunes

| Código | Significado | Acción Frontend |
|--------|-------------|-----------------|
| 400 | Bad Request | Validar datos enviados |
| 401 | Unauthorized | Redirigir a login |
| 403 | Forbidden | Mostrar mensaje de permisos |
| 404 | Not Found | Verificar ID/ruta |
| 422 | Validation Error | Mostrar errores de validación |
| 500 | Server Error | Mensaje genérico al usuario |

### Formato de Error Estándar

```json
{
  "detail": "Descripción del error",
  "errors": [
    {
      "field": "email",
      "message": "Email inválido"
    }
  ]
}
```

---

## ✅ Checklist de Integración

- [ ] Backend FastAPI corriendo en puerto 8000
- [ ] CORS configurado correctamente
- [ ] Endpoints de autenticación funcionando
- [ ] JWT tokens generándose correctamente
- [ ] Endpoints de entrevistas respondiendo
- [ ] Audio procesándose correctamente
- [ ] Análisis prosódico funcionando
- [ ] Sistema MONET evaluando competencias
- [ ] Reportes generándose en PDF/Excel
- [ ] Base de datos conectada y migraciones aplicadas

---

## 🧪 Testing de Endpoints

Puedes probar los endpoints con curl:

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'

# Crear entrevista (con token)
curl -X POST http://localhost:8000/api/entrevistas/crear \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"candidato":{"nombre":"Juan","apellido":"Pérez","email":"juan@test.com"},"perfil_id":1}'
```

O usa Postman/Insomnia con la colección incluida en `/docs`.

---

## 📞 Soporte

Para problemas de integración, contacta al equipo de desarrollo.

**Proyecto:** IT-2025-002  
**Versión:** 2.0
