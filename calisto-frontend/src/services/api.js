import axios from 'axios';

// ✅ Configuración base de Axios
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
});

// Interceptor para requests (ÚNICO - sin duplicados)
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Interceptor para responses
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      // Solo redirigir si no estamos en una página pública
      if (!window.location.pathname.startsWith('/entrevista/')) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// ==================== AUTENTICACIÓN ====================
export const authAPI = {
  // Login
  login: async (credentials) => {
    const response = await api.post('/login', credentials);
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
    }
    return response.data;
  },

  // Register
  register: async (userData) => {
    const response = await api.post('/register', userData);
    return response.data;
  },

  // Logout
  logout: () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  },

  // Verificar token
  verificarToken: async () => {
    const response = await api.get('/me');
    return response.data;
  }
};

// ==================== ENTREVISTAS ====================
export const entrevistasAPI = {
  // Crear nueva entrevista
  crear: async (data) => {
    const response = await api.post('/interviews', data);
    return response.data;
  },

  // Listar entrevistas del usuario
  listar: async (params = {}) => {
    const response = await api.get('/interviews', { params });
    return response.data;
  },

  // Obtener entrevista específica
  obtener: async (interviewId) => {
    const response = await api.get(`/interviews/${interviewId}`);
    return response.data;
  },

  // Iniciar entrevista
  iniciar: async (interviewId) => {
    const response = await api.post(`/interviews/${interviewId}/start`, {
      initial_message: "Hola, estoy listo para comenzar"
    });
    return response.data;
  },

  // Finalizar entrevista
  finalizar: async (interviewId, data = {}) => {
    const response = await api.post(`/interviews/${interviewId}/finish`, data);
    return response.data;
  },

  // Eliminar entrevista
  eliminar: async (interviewId) => {
    const response = await api.delete(`/interviews/${interviewId}`);
    return response.data;
  },

  // Estadísticas de entrevistas
  estadisticas: async () => {
    const response = await api.get('/interviews/stats/summary');
    return response.data;
  }
};

// ==================== CHAT IA ====================
export const chatAPI = {
  // Enviar mensaje
  enviarMensaje: async (interviewId, message) => {
    const response = await api.post(`/interviews/${interviewId}/chat`, {
      message: message
    });
    return response.data;
  },

  // Obtener historial de mensajes
  obtenerHistorial: async (interviewId) => {
    const response = await api.get(`/interviews/${interviewId}/messages`);
    return response.data;
  },

  // Generar pregunta
  generarPregunta: async (interviewId) => {
    const response = await api.post(`/interviews/${interviewId}/generate-question`);
    return response.data;
  }
};

// ==================== CANDIDATOS ====================
export const candidatosAPI = {
  // Listar candidatos
  listar: async (params = {}) => {
    const response = await api.get('/candidates', { params });
    return response.data;
  },

  // Obtener candidato específico
  obtener: async (candidateId) => {
    const response = await api.get(`/candidates/${candidateId}`);
    return response.data;
  },

  // Crear candidato
  crear: async (data) => {
    const response = await api.post('/candidates', data);
    return response.data;
  },

  // Actualizar candidato
  actualizar: async (candidateId, data) => {
    const response = await api.put(`/candidates/${candidateId}`, data);
    return response.data;
  },

  // Eliminar candidato
  eliminar: async (candidateId) => {
    const response = await api.delete(`/candidates/${candidateId}`);
    return response.data;
  },

  // Obtener historial de entrevistas del candidato
  obtenerHistorial: async (candidateId, params = {}) => {
    const response = await api.get(`/candidates/${candidateId}/interviews`, { params });
    return response.data;
  },

  // Estadísticas de candidatos
  estadisticas: async () => {
    const response = await api.get('/candidates/stats/summary');
    return response.data;
  },

  // Búsqueda rápida
  buscar: async (query, limit = 10) => {
    const response = await api.get('/candidates/search/quick', {
      params: { q: query, limit }
    });
    return response.data;
  }
};

// ==================== DASHBOARD ====================
export const dashboardAPI = {
  // ✅ Obtener estadísticas del dashboard
  obtenerEstadisticas: async () => {
    const response = await api.get('/api/entrevistas/stats');
    return response.data;
  },

  // ✅ Obtener entrevistas recientes con filtros avanzados
  obtenerRecientes: async (params = {}) => {
    const response = await api.get('/api/entrevistas/recientes', { params });
    return response.data;
  },

  // ✅ NUEVO: Obtener resumen de rendimiento por período
  obtenerRendimiento: async (period = 'month', monthsBack = 6) => {
    const response = await api.get('/api/dashboard/rendimiento', {
      params: { period, months_back: monthsBack }
    });
    return response.data;
  }
};

// ==================== PERFILES DE PUESTO ====================
export const perfilesAPI = {
  // Listar perfiles
  listar: async () => {
    try {
      const response = await api.get('/api/perfiles');
      return response.data;
    } catch (error) {
      // Fallback si el endpoint no existe
      console.warn('Endpoint /api/perfiles no disponible, usando datos locales');
      return {
        success: true,
        data: [
          { id: 1, nombre: "Desarrollador Full Stack", descripcion: "Desarrollo web completo" },
          { id: 2, nombre: "Product Manager", descripcion: "Gestión de productos digitales" },
          { id: 3, nombre: "Data Scientist", descripcion: "Análisis de datos e IA" },
          { id: 4, nombre: "UX Designer", descripcion: "Diseño de experiencia de usuario" },
          { id: 5, nombre: "DevOps Engineer", descripcion: "Infraestructura y deployment" },
          { id: 6, nombre: "QA Engineer", descripcion: "Control de calidad de software" }
        ]
      };
    }
  }
};

// ==================== MONET EVALUATION ====================
export const monetAPI = {
  // ✅ Generar evaluación MONET
  evaluarEntrevista: async (interviewId) => {
    const response = await api.post(`/interviews/${interviewId}/evaluate`);
    return response.data;
  },

  // ✅ Obtener evaluación existente
  obtenerEvaluacion: async (interviewId) => {
    const response = await api.get(`/interviews/${interviewId}/evaluation`);
    return response.data;
  },

  // Listar competencias MONET
  listarCompetencias: async () => {
    try {
      const response = await api.get('/monet/competencias');
      return response.data;
    } catch (error) {
      // Fallback con las 15 competencias MONET
      console.warn('Endpoint /monet/competencias no disponible, usando datos locales');
      return {
        success: true,
        competencias: [
          { key: "comunicacion_oral", nombre: "Comunicación Oral", descripcion: "Capacidad de expresión clara" },
          { key: "liderazgo", nombre: "Liderazgo", descripcion: "Capacidad de dirigir equipos" },
          { key: "trabajo_equipo", nombre: "Trabajo en Equipo", descripcion: "Colaboración efectiva" },
          { key: "resolucion_problemas", nombre: "Resolución de Problemas", descripcion: "Análisis y solución" },
          { key: "adaptabilidad", nombre: "Adaptabilidad", descripcion: "Flexibilidad ante cambios" },
          { key: "orientacion_cliente", nombre: "Orientación al Cliente", descripcion: "Enfoque en el cliente" },
          { key: "iniciativa", nombre: "Iniciativa", descripcion: "Proactividad" },
          { key: "responsabilidad", nombre: "Responsabilidad", descripcion: "Compromiso" },
          { key: "gestion_tiempo", nombre: "Gestión del Tiempo", descripcion: "Organización temporal" },
          { key: "creatividad", nombre: "Creatividad", descripcion: "Innovación" },
          { key: "tolerancia_estres", nombre: "Tolerancia al Estrés", descripcion: "Manejo de presión" },
          { key: "negociacion", nombre: "Negociación", descripcion: "Acuerdos efectivos" },
          { key: "aprendizaje_continuo", nombre: "Aprendizaje Continuo", descripcion: "Desarrollo constante" },
          { key: "orientacion_resultados", nombre: "Orientación a Resultados", descripcion: "Enfoque en metas" },
          { key: "integridad", nombre: "Integridad", descripcion: "Valores éticos" }
        ]
      };
    }
  }
};

// ==================== SISTEMA ====================
export const sistemaAPI = {
  // Información del sistema
  info: async () => {
    const response = await api.get('/api/info');
    return response.data;
  },

  // Health check
  health: async () => {
    const response = await api.get('/health');
    return response.data;
  }
};

// ==================== MAGIC LINK ====================
export const magicLinkAPI = {
  // ✅ Generar Magic Link
  generarMagicLink: async (interviewId, expiresInDays = 7) => {
    const response = await api.post(`/interviews/${interviewId}/magic-link`, null, {
      params: { expires_in_days: expiresInDays }
    });
    return response.data;
  },

  // ✅ Obtener Magic Links de una entrevista
  obtenerLinks: async (interviewId) => {
    const response = await api.get(`/interviews/${interviewId}/magic-links`);
    return response.data;
  },

  // ✅ Revocar Magic Link
  revocarLink: async (linkId) => {
    const response = await api.delete(`/magic-links/${linkId}`);
    return response.data;
  },

  // ✅ Validar Magic Link (público, sin auth)
  validarLink: async (accessToken) => {
    // Este endpoint es público, no usa el interceptor de auth
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    const response = await fetch(`${API_URL}/magic-link/validate/${accessToken}`);
    if (!response.ok) {
      throw new Error('Link inválido o expirado');
    }
    return response.json();
  },

  // ✅ Estadísticas de Magic Links
  estadisticas: async () => {
    const response = await api.get('/magic-links/stats');
    return response.data;
  }
};

// ==================== REPORTES ====================
export const reportesAPI = {
  // Descargar PDF de entrevista
  descargarPDF: async (interviewId) => {
    const response = await api.get(`/interviews/${interviewId}/report/pdf`, {
      responseType: 'blob'
    });
    
    // Crear URL para descarga
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `reporte_entrevista_${interviewId}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    
    return { success: true };
  }
};

export default api;