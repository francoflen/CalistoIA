# Calisto IA - Frontend

Sistema de Entrevistas Conversacionales basado en Inteligencia Artificial.

## 🚀 Requisitos Previos

- Node.js 18+ 
- npm o yarn
- Backend FastAPI corriendo en `http://localhost:8000`

## 📦 Instalación

1. **Clonar el repositorio o descomprimir el proyecto**

2. **Instalar dependencias:**
```bash
npm install
```

3. **Configurar variables de entorno:**
```bash
cp .env.example .env
```

Edita el archivo `.env` y configura la URL de tu backend:
```
VITE_API_URL=http://localhost:8000
```

## 🏃 Ejecución

### Modo Desarrollo
```bash
npm run dev
```

La aplicación estará disponible en `http://localhost:3000`

### Construcción para Producción
```bash
npm run build
```

### Vista Previa de Producción
```bash
npm run preview
```

## 🔧 Estructura del Proyecto

```
calisto-frontend/
├── src/
│   ├── components/         # Componentes reutilizables
│   │   └── Layout.jsx      # Layout principal con navegación
│   ├── pages/              # Páginas de la aplicación
│   │   ├── Dashboard.jsx   # Panel principal
│   │   ├── Login.jsx       # Página de login
│   │   ├── NuevaEntrevista.jsx
│   │   ├── EntrevistaActiva.jsx
│   │   ├── Resultados.jsx
│   │   ├── Perfiles.jsx
│   │   └── Candidatos.jsx
│   ├── services/           # Servicios de API
│   │   └── api.js          # Cliente HTTP y endpoints
│   ├── App.jsx             # Componente raíz
│   ├── main.jsx            # Punto de entrada
│   └── index.css           # Estilos globales
├── public/                 # Archivos estáticos
├── index.html              # HTML principal
├── package.json            # Dependencias
├── vite.config.js          # Configuración Vite
├── tailwind.config.js      # Configuración Tailwind
└── .env                    # Variables de entorno
```

## 🔌 Conexión con el Backend

El frontend se conecta al backend FastAPI mediante:

### Endpoints Principales

- **Entrevistas:**
  - `POST /api/entrevistas/crear` - Crear nueva sesión
  - `POST /api/entrevistas/{id}/iniciar` - Iniciar entrevista
  - `POST /api/entrevistas/audio` - Enviar audio de respuesta
  - `GET /api/entrevistas/{id}/pregunta` - Obtener pregunta
  - `POST /api/entrevistas/{id}/finalizar` - Finalizar entrevista

- **Análisis:**
  - `GET /api/analisis/{id}/prosodico` - Análisis prosódico
  - `GET /api/analisis/{id}/monet` - Evaluación MONET
  - `GET /api/analisis/{id}/completo` - Análisis completo

- **Reportes:**
  - `GET /api/reportes/{id}/individual` - Reporte individual
  - `POST /api/reportes/comparativo` - Reporte comparativo

- **Perfiles:**
  - `GET /api/perfiles` - Listar perfiles
  - `POST /api/perfiles` - Crear perfil
  - `PUT /api/perfiles/{id}` - Actualizar perfil
  - `DELETE /api/perfiles/{id}` - Eliminar perfil

- **Candidatos:**
  - `GET /api/candidatos` - Listar candidatos
  - `GET /api/candidatos/{id}` - Obtener candidato

### Configuración del Proxy

El proxy está configurado en `vite.config.js` para redirigir todas las peticiones que comienzan con `/api` al backend:

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
    rewrite: (path) => path.replace(/^\/api/, '')
  }
}
```

## 🎨 Características

### Tecnologías Utilizadas

- **React 18** - Framework UI
- **Vite** - Build tool rápido
- **Tailwind CSS** - Framework CSS
- **React Router** - Enrutamiento
- **Axios** - Cliente HTTP
- **Lucide React** - Iconos

### Funcionalidades Principales

✅ **Autenticación** - Login con JWT  
✅ **Dashboard** - Estadísticas y resumen  
✅ **Entrevistas** - Creación y gestión de entrevistas conversacionales  
✅ **Captura de Audio** - Grabación en tiempo real con MediaRecorder API  
✅ **Análisis Prosódico** - Visualización de métricas vocales  
✅ **Evaluación MONET** - 15+ competencias evaluadas  
✅ **Reportes** - Generación y descarga de reportes PDF/Excel  
✅ **Gestión de Perfiles** - CRUD de perfiles de puesto  
✅ **Gestión de Candidatos** - Listado y filtrado de candidatos  

## 📱 Diseño Responsive

La aplicación está optimizada para:
- 📱 Móviles (320px+)
- 📱 Tablets (768px+)
- 💻 Desktop (1024px+)

## 🔐 Seguridad

- Autenticación JWT con renovación automática
- Interceptores Axios para manejo de tokens
- Redirección automática en caso de sesión expirada
- HTTPS recomendado en producción

## 🐛 Troubleshooting

### El backend no responde
- Verifica que FastAPI esté corriendo en `http://localhost:8000`
- Revisa la configuración de CORS en el backend
- Verifica la variable `VITE_API_URL` en `.env`

### Error de permisos de micrófono
- Permite el acceso al micrófono en el navegador
- Usa HTTPS en producción (requerido por navegadores modernos)

### Errores de build
```bash
# Limpiar caché y reinstalar
rm -rf node_modules package-lock.json
npm install
```

## 📄 Licencia

Proyecto IT-2025-002 - Versión 2.0  
© 2025 Calisto IA

## 👥 Autores

Franco Cea Garnica, Belén Soto

## 🆘 Soporte

Para problemas o preguntas, contacta al equipo de desarrollo.
