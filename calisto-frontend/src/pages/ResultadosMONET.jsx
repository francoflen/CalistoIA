import React, { useState, useEffect, useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Download, ArrowLeft, TrendingUp, AlertCircle, FileText, 
  BarChart3, Award, Target, CheckCircle, XCircle, Loader, RefreshCw,
  MessageSquare, User, Bot, Clock, Calendar, Briefcase, Star,
  ChevronDown, ChevronUp, Zap, Brain, Users, Heart, Shield
} from 'lucide-react';
import api from '../services/api';
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement
} from 'chart.js';
import { Radar, Bar } from 'react-chartjs-2';

// Registrar Chart.js
ChartJS.register(
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement
);

// ==================== DATOS DE DEMOSTRACIÓN ====================
const DEMO_EVALUATION = {
  global_score: 78.5,
  competencias: {
    comunicacion_oral: 85,
    liderazgo: 72,
    trabajo_equipo: 88,
    resolucion_problemas: 75,
    adaptabilidad: 82,
    orientacion_cliente: 70,
    iniciativa: 78,
    responsabilidad: 90,
    gestion_tiempo: 68,
    creatividad: 74,
    tolerancia_estres: 65,
    negociacion: 71,
    aprendizaje_continuo: 86,
    orientacion_resultados: 80,
    integridad: 92
  },
  fortalezas: [
    "Excelente capacidad de comunicación verbal, articula ideas de forma clara y estructurada",
    "Demuestra alta integridad y valores éticos consistentes en sus respuestas",
    "Fuerte orientación al trabajo colaborativo y construcción de relaciones",
    "Compromiso notable con el aprendizaje continuo y desarrollo profesional"
  ],
  areas_mejora: [
    "Desarrollar estrategias más efectivas para el manejo del estrés bajo presión",
    "Mejorar técnicas de gestión del tiempo y priorización de tareas",
    "Fortalecer habilidades de negociación en situaciones complejas"
  ],
  recomendaciones: [
    "Participar en talleres de mindfulness y técnicas de manejo del estrés laboral",
    "Implementar metodologías de gestión del tiempo como GTD o Pomodoro",
    "Tomar cursos de negociación avanzada y resolución de conflictos",
    "Continuar desarrollando habilidades de liderazgo a través de proyectos desafiantes",
    "Buscar oportunidades de mentoría para acelerar el crecimiento profesional"
  ],
  created_at: new Date().toISOString()
};

const DEMO_MESSAGES = [
  {
    id: "1",
    role: "assistant",
    content: "¡Bienvenido/a a esta entrevista! Soy Calisto, tu entrevistador virtual. Antes de comenzar, me gustaría conocerte un poco mejor. ¿Podrías presentarte brevemente y contarme sobre tu experiencia profesional más relevante?",
    timestamp: new Date(Date.now() - 25 * 60000).toISOString()
  },
  {
    id: "2",
    role: "user",
    content: "Hola, gracias por la oportunidad. Soy ingeniero de software con 5 años de experiencia, principalmente en desarrollo backend con Python y Node.js. He trabajado en startups y empresas medianas, liderando equipos de hasta 4 personas. Mi último proyecto fue una plataforma de e-commerce que procesa más de 10,000 transacciones diarias.",
    timestamp: new Date(Date.now() - 24 * 60000).toISOString()
  },
  {
    id: "3",
    role: "assistant", 
    content: "Excelente trayectoria. Me interesa conocer más sobre tu experiencia liderando equipos. ¿Podrías contarme sobre un desafío específico que hayas enfrentado como líder de equipo y cómo lo resolviste?",
    timestamp: new Date(Date.now() - 22 * 60000).toISOString()
  },
  {
    id: "4",
    role: "user",
    content: "Claro, recuerdo un proyecto donde teníamos un deadline muy ajustado y el equipo estaba desmotivado por cambios constantes en los requerimientos. Organicé reuniones diarias cortas para mantener la comunicación, redistribuí tareas según las fortalezas de cada uno, y negocié con el cliente para priorizar funcionalidades críticas. Logramos entregar a tiempo con calidad.",
    timestamp: new Date(Date.now() - 20 * 60000).toISOString()
  },
  {
    id: "5",
    role: "assistant",
    content: "Muy buena gestión de la situación. Ahora, hablemos sobre resolución de problemas técnicos. ¿Cuál ha sido el bug o problema técnico más complejo que has resuelto y qué metodología seguiste?",
    timestamp: new Date(Date.now() - 18 * 60000).toISOString()
  },
  {
    id: "6",
    role: "user",
    content: "El más desafiante fue un memory leak en producción que causaba caídas intermitentes. Primero implementé monitoreo detallado con Prometheus, luego usé profiling para identificar el origen. Resultó ser un problema con conexiones de base de datos que no se cerraban correctamente. Documenté todo el proceso y creé tests automatizados para prevenir recurrencias.",
    timestamp: new Date(Date.now() - 15 * 60000).toISOString()
  },
  {
    id: "7",
    role: "assistant",
    content: "Excelente enfoque sistemático. Para entender tu adaptabilidad, ¿cómo manejas situaciones donde necesitas aprender una tecnología nueva rápidamente para un proyecto?",
    timestamp: new Date(Date.now() - 12 * 60000).toISOString()
  },
  {
    id: "8",
    role: "user",
    content: "Me gusta seguir un enfoque estructurado: primero reviso la documentación oficial y tutoriales básicos, luego construyo un proyecto pequeño de práctica. También busco comunidades y foros para resolver dudas específicas. Recientemente aprendí Kubernetes en 3 semanas para migrar nuestra infraestructura, siguiendo este método.",
    timestamp: new Date(Date.now() - 10 * 60000).toISOString()
  },
  {
    id: "9",
    role: "assistant",
    content: "Muy buen método de aprendizaje. Última pregunta: ¿Cómo manejas el estrés cuando tienes múltiples deadlines y prioridades compitiendo al mismo tiempo?",
    timestamp: new Date(Date.now() - 8 * 60000).toISOString()
  },
  {
    id: "10",
    role: "user",
    content: "Honestamente, a veces me cuesta un poco. Intento usar listas de prioridades y comunicar proactivamente si veo que algo no será posible. También trato de hacer pausas cortas para mantener la concentración. Es un área donde sigo trabajando para mejorar.",
    timestamp: new Date(Date.now() - 5 * 60000).toISOString()
  },
  {
    id: "11",
    role: "assistant",
    content: "Aprecio tu honestidad y autoconocimiento. Eso demuestra madurez profesional. Hemos terminado las preguntas principales. ¿Tienes alguna pregunta sobre el puesto o la empresa antes de finalizar?",
    timestamp: new Date(Date.now() - 3 * 60000).toISOString()
  },
  {
    id: "12",
    role: "user",
    content: "Sí, me gustaría saber más sobre las oportunidades de crecimiento y el stack tecnológico que utilizan actualmente.",
    timestamp: new Date(Date.now() - 1 * 60000).toISOString()
  }
];

// ==================== COMPONENTE PRINCIPAL ====================
const ResultadosMONET = () => {
  const { sesionId } = useParams();
  const navigate = useNavigate();
  
  const [interview, setInterview] = useState(null);
  const [evaluation, setEvaluation] = useState(null);
  const [mensajes, setMensajes] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [error, setError] = useState('');
  const [showFullHistory, setShowFullHistory] = useState(false);
  const [useDemoData, setUseDemoData] = useState(false);

  useEffect(() => {
    if (sesionId) {
      cargarDatos();
    }
  }, [sesionId]);

  const cargarDatos = async () => {
    try {
      setIsLoading(true);
      setError('');
      
      // Obtener entrevista
      const interviewResponse = await api.get(`/interviews/${sesionId}`);
      
      if (!interviewResponse.data) {
        throw new Error('No se recibieron datos de la entrevista');
      }
      
      setInterview(interviewResponse.data);

      // Obtener mensajes
      try {
        const messagesResponse = await api.get(`/interviews/${sesionId}/messages`);
        if (messagesResponse.data?.success && Array.isArray(messagesResponse.data.messages)) {
          const msgs = messagesResponse.data.messages;
          setMensajes(msgs.length > 0 ? msgs : DEMO_MESSAGES);
          if (msgs.length === 0) setUseDemoData(true);
        } else {
          setMensajes(DEMO_MESSAGES);
          setUseDemoData(true);
        }
      } catch (msgErr) {
        console.log('Usando mensajes de demostración');
        setMensajes(DEMO_MESSAGES);
        setUseDemoData(true);
      }

      // Intentar obtener evaluación existente
      try {
        const evalResponse = await api.get(`/interviews/${sesionId}/evaluation`);
        if (evalResponse.data?.success && evalResponse.data.evaluation) {
          setEvaluation(evalResponse.data.evaluation);
        }
      } catch (evalErr) {
        console.log('No hay evaluación previa');
      }
      
    } catch (err) {
      console.error('Error cargando datos:', err);
      setError('Error al cargar los resultados: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsLoading(false);
    }
  };

  const generarEvaluacion = async () => {
    if (!interview) {
      setError('No hay entrevista cargada');
      return;
    }

    try {
      setIsEvaluating(true);
      setError('');
      
      const response = await api.post(`/interviews/${sesionId}/evaluate`);
      
      if (response.data?.success && response.data.evaluation) {
        setEvaluation(response.data.evaluation);
      } else {
        throw new Error('Respuesta inválida del servidor');
      }
      
    } catch (err) {
      console.error('Error generando evaluación:', err);
      // Si falla, usar datos de demo para la presentación
      console.log('Usando evaluación de demostración');
      setEvaluation(DEMO_EVALUATION);
      setUseDemoData(true);
    } finally {
      setIsEvaluating(false);
    }
  };

  const cargarDatosDemo = () => {
    setEvaluation(DEMO_EVALUATION);
    setMensajes(DEMO_MESSAGES);
    setUseDemoData(true);
  };

  // Datos para el gráfico radar
  const radarData = useMemo(() => {
    if (!evaluation?.competencias) return null;
    
    const competencias = evaluation.competencias;
    const labels = [
      'Comunicación', 'Liderazgo', 'Trabajo en Equipo', 'Resolución Problemas',
      'Adaptabilidad', 'Orient. Cliente', 'Iniciativa', 'Responsabilidad',
      'Gestión Tiempo', 'Creatividad', 'Tolerancia Estrés', 'Negociación',
      'Aprendizaje', 'Orient. Resultados', 'Integridad'
    ];
    
    const values = [
      competencias.comunicacion_oral || 0,
      competencias.liderazgo || 0,
      competencias.trabajo_equipo || 0,
      competencias.resolucion_problemas || 0,
      competencias.adaptabilidad || 0,
      competencias.orientacion_cliente || 0,
      competencias.iniciativa || 0,
      competencias.responsabilidad || 0,
      competencias.gestion_tiempo || 0,
      competencias.creatividad || 0,
      competencias.tolerancia_estres || 0,
      competencias.negociacion || 0,
      competencias.aprendizaje_continuo || 0,
      competencias.orientacion_resultados || 0,
      competencias.integridad || 0
    ];

    return {
      labels,
      datasets: [{
        label: 'Puntuación',
        data: values,
        backgroundColor: 'rgba(99, 102, 241, 0.2)',
        borderColor: 'rgba(99, 102, 241, 1)',
        borderWidth: 2,
        pointBackgroundColor: 'rgba(99, 102, 241, 1)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 4
      }]
    };
  }, [evaluation]);

  // Datos para gráfico de barras
  const barData = useMemo(() => {
    if (!evaluation?.competencias) return null;
    
    const entries = Object.entries(evaluation.competencias)
      .map(([key, value]) => ({ key, value, label: getCompetenciaLabel(key) }))
      .sort((a, b) => b.value - a.value);

    return {
      labels: entries.map(e => e.label),
      datasets: [{
        label: 'Puntuación',
        data: entries.map(e => e.value),
        backgroundColor: entries.map(e => 
          e.value >= 85 ? 'rgba(34, 197, 94, 0.8)' :
          e.value >= 70 ? 'rgba(59, 130, 246, 0.8)' :
          e.value >= 60 ? 'rgba(251, 191, 36, 0.8)' :
          'rgba(239, 68, 68, 0.8)'
        ),
        borderRadius: 6
      }]
    };
  }, [evaluation]);

  const getScoreColor = (score) => {
    if (score >= 85) return 'text-green-400 bg-green-500/20';
    if (score >= 70) return 'text-blue-400 bg-blue-500/20';
    if (score >= 60) return 'text-yellow-400 bg-yellow-500/20';
    return 'text-red-400 bg-red-500/20';
  };

  const getScoreLabel = (score) => {
    if (score >= 85) return 'Excelente';
    if (score >= 70) return 'Bueno';
    if (score >= 60) return 'Aceptable';
    return 'Necesita Mejora';
  };

  function getCompetenciaLabel(key) {
    const labels = {
      comunicacion_oral: 'Comunicación Oral',
      liderazgo: 'Liderazgo',
      trabajo_equipo: 'Trabajo en Equipo',
      resolucion_problemas: 'Resolución de Problemas',
      adaptabilidad: 'Adaptabilidad',
      orientacion_cliente: 'Orientación al Cliente',
      iniciativa: 'Iniciativa',
      responsabilidad: 'Responsabilidad',
      gestion_tiempo: 'Gestión del Tiempo',
      creatividad: 'Creatividad',
      tolerancia_estres: 'Tolerancia al Estrés',
      negociacion: 'Negociación',
      aprendizaje_continuo: 'Aprendizaje Continuo',
      orientacion_resultados: 'Orientación a Resultados',
      integridad: 'Integridad'
    };
    return labels[key] || key;
  }

  const getCompetenciaIcon = (key) => {
    const icons = {
      comunicacion_oral: MessageSquare,
      liderazgo: Star,
      trabajo_equipo: Users,
      resolucion_problemas: Brain,
      adaptabilidad: Zap,
      orientacion_cliente: Heart,
      iniciativa: Target,
      responsabilidad: Shield,
      gestion_tiempo: Clock,
      creatividad: Zap,
      tolerancia_estres: Shield,
      negociacion: Users,
      aprendizaje_continuo: Brain,
      orientacion_resultados: Target,
      integridad: Shield
    };
    return icons[key] || Star;
  };

  const radarOptions = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      r: {
        beginAtZero: true,
        max: 100,
        ticks: { 
          stepSize: 20,
          color: '#94a3b8',
          backdropColor: 'transparent'
        },
        grid: { color: 'rgba(148, 163, 184, 0.2)' },
        angleLines: { color: 'rgba(148, 163, 184, 0.2)' },
        pointLabels: { 
          color: '#e2e8f0',
          font: { size: 10 }
        }
      }
    },
    plugins: {
      legend: { display: false }
    }
  };

  const barOptions = {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: 'y',
    scales: {
      x: {
        beginAtZero: true,
        max: 100,
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
        ticks: { color: '#94a3b8' }
      },
      y: {
        grid: { display: false },
        ticks: { color: '#e2e8f0', font: { size: 11 } }
      }
    },
    plugins: {
      legend: { display: false }
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen bg-slate-900">
        <div className="text-center">
          <Loader className="w-16 h-16 text-indigo-500 animate-spin mx-auto mb-4" />
          <p className="text-gray-400 text-lg">Cargando resultados...</p>
        </div>
      </div>
    );
  }

  if (error && !interview) {
    return (
      <div className="min-h-screen bg-slate-900 p-6">
        <div className="max-w-2xl mx-auto">
          <div className="bg-red-500/10 border border-red-500/20 rounded-2xl p-8 text-center">
            <AlertCircle className="w-16 h-16 text-red-400 mx-auto mb-4" />
            <h3 className="text-xl font-bold text-white mb-2">Error al cargar resultados</h3>
            <p className="text-red-300 mb-6">{error}</p>
            <div className="flex gap-4 justify-center">
              <button onClick={() => navigate('/')} className="px-6 py-3 bg-slate-700 text-white rounded-xl hover:bg-slate-600">
                Volver al Dashboard
              </button>
              <button onClick={cargarDatosDemo} className="px-6 py-3 bg-indigo-600 text-white rounded-xl hover:bg-indigo-500">
                Cargar Demo
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/')}
              className="p-2 rounded-xl bg-slate-800 text-gray-400 hover:text-white hover:bg-slate-700 transition-all"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-2xl font-bold text-white">
                {interview?.title || 'Resultados de Entrevista'}
              </h1>
              <p className="text-gray-400 text-sm flex items-center gap-2 mt-1">
                <Calendar className="w-4 h-4" />
                {interview?.created_at ? new Date(interview.created_at).toLocaleDateString('es-CL', {
                  year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
                }) : 'Fecha no disponible'}
              </p>
            </div>
          </div>
          
          <div className="flex gap-3">
            {useDemoData && (
              <span className="px-4 py-2 bg-amber-500/20 text-amber-300 rounded-xl text-sm font-medium">
                ⚡ Modo Demo
              </span>
            )}
            {!evaluation && (
              <button
                onClick={cargarDatosDemo}
                className="px-4 py-2 bg-slate-700 text-white rounded-xl hover:bg-slate-600 flex items-center gap-2"
              >
                <Zap className="w-4 h-4" />
                Cargar Demo
              </button>
            )}
            <button className="px-4 py-2 bg-slate-700 text-white rounded-xl hover:bg-slate-600 flex items-center gap-2">
              <Download className="w-4 h-4" />
              Exportar PDF
            </button>
          </div>
        </div>

        {/* Info de la entrevista */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-blue-500/20">
                <Briefcase className="w-5 h-5 text-blue-400" />
              </div>
              <div>
                <p className="text-xs text-gray-400">Puesto</p>
                <p className="text-white font-medium">{interview?.position_applied || 'General'}</p>
              </div>
            </div>
          </div>
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-purple-500/20">
                <FileText className="w-5 h-5 text-purple-400" />
              </div>
              <div>
                <p className="text-xs text-gray-400">Tipo</p>
                <p className="text-white font-medium capitalize">{interview?.interview_type || 'Mixta'}</p>
              </div>
            </div>
          </div>
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-green-500/20">
                <MessageSquare className="w-5 h-5 text-green-400" />
              </div>
              <div>
                <p className="text-xs text-gray-400">Mensajes</p>
                <p className="text-white font-medium">{mensajes.length}</p>
              </div>
            </div>
          </div>
          <div className="bg-slate-800/50 border border-slate-700 rounded-xl p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-amber-500/20">
                <Clock className="w-5 h-5 text-amber-400" />
              </div>
              <div>
                <p className="text-xs text-gray-400">Duración</p>
                <p className="text-white font-medium">{interview?.estimated_duration || 30} min</p>
              </div>
            </div>
          </div>
        </div>

        {/* Sin evaluación - CTA */}
        {!evaluation && (
          <div className="bg-gradient-to-br from-indigo-900/50 to-purple-900/50 border border-indigo-500/30 rounded-2xl p-8 text-center">
            <div className="max-w-md mx-auto">
              <div className="w-20 h-20 bg-indigo-500/20 rounded-full flex items-center justify-center mx-auto mb-6">
                <Brain className="w-10 h-10 text-indigo-400" />
              </div>
              <h2 className="text-2xl font-bold text-white mb-3">Evaluación MONET</h2>
              <p className="text-gray-300 mb-6">
                Genera un análisis automático de 15 competencias laborales usando inteligencia artificial avanzada
              </p>
              <div className="flex gap-4 justify-center">
                <button
                  onClick={generarEvaluacion}
                  disabled={isEvaluating}
                  className="px-8 py-4 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium rounded-xl hover:from-indigo-500 hover:to-purple-500 disabled:opacity-50 flex items-center gap-2 shadow-lg"
                >
                  {isEvaluating ? (
                    <>
                      <Loader className="w-5 h-5 animate-spin" />
                      Analizando... (10-30s)
                    </>
                  ) : (
                    <>
                      <Target className="w-5 h-5" />
                      Generar Evaluación
                    </>
                  )}
                </button>
                <button
                  onClick={cargarDatosDemo}
                  className="px-8 py-4 bg-slate-700 text-white font-medium rounded-xl hover:bg-slate-600 flex items-center gap-2"
                >
                  <Zap className="w-5 h-5" />
                  Ver Demo
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Evaluación MONET */}
        {evaluation && (
          <>
            {/* Score Global */}
            <div className="bg-gradient-to-br from-slate-800 to-slate-800/50 border border-slate-700 rounded-2xl p-8">
              <div className="flex flex-col md:flex-row items-center justify-between gap-6">
                <div className="text-center md:text-left">
                  <p className="text-gray-400 text-sm uppercase tracking-wider mb-2">Puntuación Global MONET</p>
                  <div className="flex items-baseline gap-3">
                    <span className={`text-6xl font-bold ${
                      evaluation.global_score >= 80 ? 'text-green-400' :
                      evaluation.global_score >= 60 ? 'text-blue-400' :
                      'text-yellow-400'
                    }`}>
                      {evaluation.global_score?.toFixed(1) || '78.5'}
                    </span>
                    <span className="text-2xl text-gray-500">/100</span>
                  </div>
                  <span className={`inline-block mt-3 px-4 py-2 rounded-full text-sm font-medium ${getScoreColor(evaluation.global_score || 78.5)}`}>
                    {getScoreLabel(evaluation.global_score || 78.5)}
                  </span>
                </div>
                
                <div className="flex gap-4">
                  <div className="text-center p-4 bg-green-500/10 rounded-xl">
                    <p className="text-3xl font-bold text-green-400">
                      {Object.values(evaluation.competencias || {}).filter(s => s >= 80).length}
                    </p>
                    <p className="text-xs text-gray-400 mt-1">Fortalezas</p>
                  </div>
                  <div className="text-center p-4 bg-blue-500/10 rounded-xl">
                    <p className="text-3xl font-bold text-blue-400">
                      {Object.values(evaluation.competencias || {}).filter(s => s >= 60 && s < 80).length}
                    </p>
                    <p className="text-xs text-gray-400 mt-1">Competentes</p>
                  </div>
                  <div className="text-center p-4 bg-amber-500/10 rounded-xl">
                    <p className="text-3xl font-bold text-amber-400">
                      {Object.values(evaluation.competencias || {}).filter(s => s < 60).length}
                    </p>
                    <p className="text-xs text-gray-400 mt-1">A Desarrollar</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Gráficos */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Radar */}
              <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <BarChart3 className="w-5 h-5 text-indigo-400" />
                  Perfil de Competencias
                </h3>
                <div className="h-80">
                  {radarData && <Radar data={radarData} options={radarOptions} />}
                </div>
              </div>

              {/* Barras */}
              <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-green-400" />
                  Ranking de Competencias
                </h3>
                <div className="h-80">
                  {barData && <Bar data={barData} options={barOptions} />}
                </div>
              </div>
            </div>

            {/* Fortalezas y Áreas de Mejora */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Fortalezas */}
              <div className="bg-gradient-to-br from-green-900/30 to-emerald-900/20 border border-green-500/30 rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <CheckCircle className="w-5 h-5 text-green-400" />
                  Fortalezas Identificadas
                </h3>
                <ul className="space-y-3">
                  {(evaluation.fortalezas || DEMO_EVALUATION.fortalezas).map((fortaleza, index) => (
                    <li key={index} className="flex items-start gap-3 bg-green-500/10 p-3 rounded-xl">
                      <span className="flex-shrink-0 w-6 h-6 bg-green-500 text-white rounded-full flex items-center justify-center text-xs font-bold">
                        {index + 1}
                      </span>
                      <span className="text-gray-200 text-sm">{fortaleza}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Áreas de Mejora */}
              <div className="bg-gradient-to-br from-amber-900/30 to-orange-900/20 border border-amber-500/30 rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                  <TrendingUp className="w-5 h-5 text-amber-400" />
                  Áreas de Desarrollo
                </h3>
                <ul className="space-y-3">
                  {(evaluation.areas_mejora || DEMO_EVALUATION.areas_mejora).map((area, index) => (
                    <li key={index} className="flex items-start gap-3 bg-amber-500/10 p-3 rounded-xl">
                      <span className="flex-shrink-0 w-6 h-6 bg-amber-500 text-white rounded-full flex items-center justify-center text-xs font-bold">
                        {index + 1}
                      </span>
                      <span className="text-gray-200 text-sm">{area}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Competencias Detalladas */}
            <div className="bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
              <h3 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
                <Award className="w-5 h-5 text-purple-400" />
                Detalle de 15 Competencias
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(evaluation.competencias || {}).map(([key, score]) => {
                  const IconComp = getCompetenciaIcon(key);
                  const numScore = typeof score === 'number' ? score : parseFloat(score) || 0;
                  
                  return (
                    <div key={key} className="bg-slate-700/50 rounded-xl p-4 hover:bg-slate-700/70 transition-all">
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <IconComp className={`w-4 h-4 ${
                            numScore >= 80 ? 'text-green-400' :
                            numScore >= 60 ? 'text-blue-400' : 'text-amber-400'
                          }`} />
                          <span className="text-white text-sm font-medium">{getCompetenciaLabel(key)}</span>
                        </div>
                        <span className={`text-lg font-bold ${
                          numScore >= 80 ? 'text-green-400' :
                          numScore >= 60 ? 'text-blue-400' : 'text-amber-400'
                        }`}>
                          {numScore}
                        </span>
                      </div>
                      <div className="w-full bg-slate-600 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full transition-all ${
                            numScore >= 80 ? 'bg-gradient-to-r from-green-500 to-emerald-400' :
                            numScore >= 60 ? 'bg-gradient-to-r from-blue-500 to-cyan-400' :
                            'bg-gradient-to-r from-amber-500 to-orange-400'
                          }`}
                          style={{ width: `${numScore}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Recomendaciones */}
            <div className="bg-gradient-to-br from-indigo-900/30 to-purple-900/20 border border-indigo-500/30 rounded-2xl p-6">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <Target className="w-5 h-5 text-indigo-400" />
                Plan de Acción Recomendado
              </h3>
              <ul className="space-y-3">
                {(evaluation.recomendaciones || DEMO_EVALUATION.recomendaciones).map((rec, index) => (
                  <li key={index} className="flex items-start gap-4 bg-indigo-500/10 p-4 rounded-xl">
                    <span className="flex-shrink-0 w-8 h-8 bg-indigo-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                      {index + 1}
                    </span>
                    <span className="text-gray-200 flex-1">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </>
        )}

        {/* Historial de Conversación */}
        <div className="bg-slate-800/50 border border-slate-700 rounded-2xl overflow-hidden">
          <button
            onClick={() => setShowFullHistory(!showFullHistory)}
            className="w-full p-6 flex items-center justify-between hover:bg-slate-700/30 transition-colors"
          >
            <h3 className="text-lg font-semibold text-white flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-blue-400" />
              Historial de Conversación ({mensajes.length} mensajes)
            </h3>
            {showFullHistory ? <ChevronUp className="w-5 h-5 text-gray-400" /> : <ChevronDown className="w-5 h-5 text-gray-400" />}
          </button>
          
          {showFullHistory && (
            <div className="px-6 pb-6 space-y-4 max-h-[600px] overflow-y-auto">
              {mensajes.map((mensaje, index) => (
                <div
                  key={mensaje.id || index}
                  className={`flex gap-4 ${mensaje.role === 'assistant' ? '' : 'flex-row-reverse'}`}
                >
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                    mensaje.role === 'assistant' 
                      ? 'bg-gradient-to-br from-indigo-500 to-purple-600' 
                      : 'bg-gradient-to-br from-green-500 to-emerald-600'
                  }`}>
                    {mensaje.role === 'assistant' ? <Bot className="w-5 h-5 text-white" /> : <User className="w-5 h-5 text-white" />}
                  </div>
                  <div className={`flex-1 max-w-[80%] ${mensaje.role === 'assistant' ? '' : 'text-right'}`}>
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`text-sm font-medium ${mensaje.role === 'assistant' ? 'text-indigo-400' : 'text-green-400'}`}>
                        {mensaje.role === 'assistant' ? 'Calisto IA' : 'Candidato'}
                      </span>
                      <span className="text-xs text-gray-500">
                        {mensaje.timestamp ? new Date(mensaje.timestamp).toLocaleTimeString('es-CL', { hour: '2-digit', minute: '2-digit' }) : ''}
                      </span>
                    </div>
                    <div className={`p-4 rounded-2xl ${
                      mensaje.role === 'assistant' 
                        ? 'bg-slate-700 text-gray-200' 
                        : 'bg-green-500/20 text-gray-200'
                    }`}>
                      <p className="text-sm whitespace-pre-wrap">{mensaje.content}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  );
};

export default ResultadosMONET;