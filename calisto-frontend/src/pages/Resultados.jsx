import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Download, ArrowLeft, AlertCircle, FileText, BarChart3, Target, Loader } from 'lucide-react';
import api, { reportesAPI } from '../services/api';

const Resultados = () => {
  const { sesionId } = useParams();
  const navigate = useNavigate();
  
  const [interview, setInterview] = useState(null);
  const [mensajes, setMensajes] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isDownloading, setIsDownloading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    cargarResultados();
  }, [sesionId]);

  const cargarResultados = async () => {
    try {
      setIsLoading(true);
      
      const interviewResponse = await api.get(`/interviews/${sesionId}`);
      const fetchedInterview = interviewResponse.data;
      setInterview(fetchedInterview);

      const messagesResponse = await api.get(`/interviews/${sesionId}/messages`);
      if (messagesResponse.data.success && messagesResponse.data.messages) {
        setMensajes(messagesResponse.data.messages);
      }
      
    } catch (err) {
      console.error('Error cargando resultados:', err);
      setError('Error al cargar los resultados: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsLoading(false);
    }
  };

  // ✅ Función de descarga de PDF funcional
  const descargarPDF = async () => {
    try {
      setIsDownloading(true);
      await reportesAPI.descargarPDF(sesionId);
    } catch (err) {
      console.error('Error descargando PDF:', err);
      alert('Error al descargar el PDF. Por favor, intenta de nuevo.');
    } finally {
      setIsDownloading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-400">Cargando resultados...</p>
        </div>
      </div>
    );
  }

  if (error || !interview) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-6 flex items-start">
          <AlertCircle className="w-6 h-6 text-red-400 mr-3 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="text-lg font-semibold text-red-300 mb-2">Error al cargar resultados</h3>
            <p className="text-red-200">{error || 'No se pudo cargar la entrevista'}</p>
            <button onClick={() => navigate('/')} className="btn-primary mt-4">
              Volver al Dashboard
            </button>
          </div>
        </div>
      </div>
    );
  }

  const getStatusBadge = (status) => {
    const styles = {
      created: 'bg-gray-500/20 text-gray-300 border border-gray-500/30',
      in_progress: 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30',
      completed: 'bg-green-500/20 text-green-300 border border-green-500/30',
      cancelled: 'bg-red-500/20 text-red-300 border border-red-500/30'
    };
    
    const labels = {
      created: 'Creada',
      in_progress: 'En Progreso',
      completed: 'Completada',
      cancelled: 'Cancelada'
    };
    
    return (
      <span className={`px-3 py-1 rounded-full text-sm font-medium ${styles[status] || styles.created}`}>
        {labels[status] || status}
      </span>
    );
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => navigate('/')}
          className="flex items-center text-gray-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-5 h-5 mr-2" />
          Volver al Dashboard
        </button>
        <div className="flex gap-3">
          {interview.status === 'completed' && (
            <button
              onClick={() => navigate(`/resultados-monet/${sesionId}`)}
              className="btn-primary flex items-center"
            >
              <Target className="w-5 h-5 mr-2" />
              Ver Evaluación MONET
            </button>
          )}
          {/* ✅ Botón de descarga funcional */}
          <button
            className="flex items-center px-4 py-2 rounded-lg bg-gray-700 text-gray-200 hover:bg-gray-600 border border-gray-600 transition-colors disabled:opacity-50"
            onClick={descargarPDF}
            disabled={isDownloading}
          >
            {isDownloading ? (
              <>
                <Loader className="w-5 h-5 mr-2 animate-spin" />
                Descargando...
              </>
            ) : (
              <>
                <Download className="w-5 h-5 mr-2" />
                Descargar Resultados
              </>
            )}
          </button>
        </div>
      </div>

      {/* Información de la Entrevista */}
      <div className="card">
        <div className="flex items-start justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-white">{interview.title}</h1>
            <p className="text-lg text-gray-400 mt-1">
              {interview.candidate_name || 'Sin candidato'} - {interview.position_applied || 'Sin puesto'}
            </p>
            <p className="text-sm text-gray-500 mt-2">
              Creada: {new Date(interview.created_at).toLocaleString('es-CL')}
            </p>
            {interview.completed_at && (
              <p className="text-sm text-gray-500">
                Completada: {new Date(interview.completed_at).toLocaleString('es-CL')}
              </p>
            )}
          </div>
          <div className="text-right">
            {getStatusBadge(interview.status)}
            <div className="mt-3 text-sm text-gray-400">
              <p>Tipo: {interview.interview_type}</p>
              <p>Duración estimada: {interview.estimated_duration} min</p>
              {interview.actual_duration && (
                <p>Duración real: {interview.actual_duration} min</p>
              )}
            </div>
          </div>
        </div>

        {interview.description && (
          <div className="bg-gray-700/50 rounded-lg p-4 mb-4 border border-gray-600">
            <h3 className="font-semibold text-gray-200 mb-2">Descripción</h3>
            <p className="text-gray-300">{interview.description}</p>
          </div>
        )}

        {interview.user_feedback && (
          <div className="bg-blue-500/10 rounded-lg p-4 border border-blue-500/30">
            <h3 className="font-semibold text-blue-300 mb-2">Feedback</h3>
            <p className="text-blue-200">{interview.user_feedback}</p>
          </div>
        )}
      </div>

      {/* Historial de Conversación */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-6 flex items-center">
          <BarChart3 className="w-6 h-6 mr-2 text-blue-500" />
          Historial de Conversación
        </h2>

        {mensajes.length === 0 ? (
          <div className="text-center py-12">
            <FileText className="w-16 h-16 text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-300 mb-2">
              No hay mensajes
            </h3>
            <p className="text-gray-500">
              Esta entrevista aún no tiene conversación registrada
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {mensajes.map((mensaje, index) => (
              <div
                key={index}
                className={`p-4 rounded-lg ${
                  mensaje.role === 'assistant'
                    ? 'bg-blue-500/10 border-l-4 border-blue-500'
                    : 'bg-green-500/10 border-l-4 border-green-500'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className={`text-sm font-semibold ${
                    mensaje.role === 'assistant' ? 'text-blue-300' : 'text-green-300'
                  }`}>
                    {mensaje.role === 'assistant' ? '🤖 Calisto IA' : '👤 Candidato'}
                  </span>
                  <span className="text-xs text-gray-500">
                    {new Date(mensaje.timestamp).toLocaleTimeString('es-CL')}
                  </span>
                </div>
                <p className="text-gray-200 whitespace-pre-wrap">{mensaje.content}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Estadísticas Básicas - ✅ COLORES OSCUROS */}
      <div className="card">
        <h2 className="text-xl font-bold text-white mb-6">Estadísticas de la Entrevista</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-6 bg-blue-500/10 rounded-lg border border-blue-500/30">
            <div className="text-3xl font-bold text-blue-400 mb-2">
              {interview.questions_count || 0}
            </div>
            <p className="text-sm text-gray-400">Preguntas Realizadas</p>
          </div>
          
          <div className="text-center p-6 bg-green-500/10 rounded-lg border border-green-500/30">
            <div className="text-3xl font-bold text-green-400 mb-2">
              {mensajes.length}
            </div>
            <p className="text-sm text-gray-400">Mensajes Totales</p>
          </div>
          
          <div className="text-center p-6 bg-purple-500/10 rounded-lg border border-purple-500/30">
            <div className="text-3xl font-bold text-purple-400 mb-2">
              {interview.actual_duration || interview.estimated_duration}
            </div>
            <p className="text-sm text-gray-400">Minutos de Duración</p>
          </div>
        </div>
      </div>

      {/* Evaluación MONET Disponible - ✅ COLORES OSCUROS */}
      {interview.status === 'completed' && (
        <div className="card bg-gradient-to-r from-blue-500/10 to-indigo-500/10 border border-blue-500/30">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h2 className="text-xl font-bold text-white mb-4 flex items-center">
                <Target className="w-6 h-6 mr-2 text-blue-400" />
                📊 Evaluación MONET Disponible
              </h2>
              <p className="text-gray-300 mb-4">
                Genera un análisis automático de <strong className="text-white">15 competencias laborales</strong> usando IA.
                El sistema analizará toda la conversación y generará:
              </p>
              <ul className="space-y-2 text-gray-300 mb-6">
                <li className="flex items-start">
                  <span className="mr-2 text-green-400">✅</span>
                  <span>Evaluación de 15 competencias MONET con scores detallados</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2 text-green-400">✅</span>
                  <span>Identificación de fortalezas y áreas de mejora</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2 text-green-400">✅</span>
                  <span>Plan de acción con recomendaciones personalizadas</span>
                </li>
                <li className="flex items-start">
                  <span className="mr-2 text-green-400">✅</span>
                  <span>Análisis completo del historial de conversación</span>
                </li>
              </ul>
            </div>
          </div>
          <button
            onClick={() => navigate(`/resultados-monet/${sesionId}`)}
            className="w-full flex items-center justify-center bg-blue-600 hover:bg-blue-700 text-white font-semibold text-lg py-3 rounded-lg transition-colors"
          >
            <Target className="w-6 h-6 mr-2" />
            Ir a Evaluación MONET
          </button>
        </div>
      )}

      {/* Acciones */}
      <div className="card">
        <div className="flex gap-4">
          <button
            onClick={() => navigate('/')}
            className="flex-1 flex items-center justify-center bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 mr-2" />
            Volver al Dashboard
          </button>
          {interview.status !== 'completed' && interview.status !== 'cancelled' && (
            <button
              onClick={() => navigate(`/entrevista/${sesionId}`)}
              className="flex-1 flex items-center justify-center bg-gray-700 hover:bg-gray-600 text-white font-semibold py-3 rounded-lg border border-gray-600 transition-colors"
            >
              Continuar Entrevista
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default Resultados;