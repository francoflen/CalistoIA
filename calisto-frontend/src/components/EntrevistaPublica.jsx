import React, { useState, useEffect, useRef } from 'react';
import { useParams } from 'react-router-dom';
import { 
  CheckCircle, XCircle, Loader2, Clock, User, Briefcase, 
  Send, StopCircle, AlertCircle, MessageCircle, Bot 
} from 'lucide-react';

const EntrevistaPublica = () => {
  const { accessToken } = useParams();
  
  // Estados de validaciÃ³n
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [entrevistaData, setEntrevistaData] = useState(null);
  const [candidateData, setCandidateData] = useState(null);
  const [validationResult, setValidationResult] = useState(null);
  
  // Estados del chat
  const [chatStarted, setChatStarted] = useState(false);
  const [mensajes, setMensajes] = useState([]);
  const [mensajeActual, setMensajeActual] = useState('');
  const [isLoadingMessage, setIsLoadingMessage] = useState(false);
  const [chatError, setChatError] = useState('');
  const [duracion, setDuracion] = useState(0);
  const [completed, setCompleted] = useState(false);
  
  const messagesEndRef = useRef(null);
  const timerRef = useRef(null);

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

  useEffect(() => {
    validateAccessToken();
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [accessToken]);

  useEffect(() => {
    scrollToBottom();
  }, [mensajes]);

  useEffect(() => {
    if (chatStarted && !completed) {
      timerRef.current = setInterval(() => {
        setDuracion(prev => prev + 1);
      }, 1000);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [chatStarted, completed]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const validateAccessToken = async () => {
    setLoading(true);
    setError(null);

    try {
      // PRIMERO: Intentar como magic link (access_token)
      let response = await fetch(
        `${API_URL}/magic-link/validate/${accessToken}`,
        {
          method: 'GET',
          headers: { 'Content-Type': 'application/json' }
        }
      );

      // Si falla (404), intentar como interview_id directo
      if (!response.ok && response.status === 404) {
        console.log('No es magic link, intentando como interview_id...');
        
        // Obtener token del usuario autenticado
        const token = localStorage.getItem('token');
        
        if (!token) {
          throw new Error('Debes iniciar sesión para acceder a esta entrevista');
        }
        
        // Obtener datos de la entrevista directamente
        response = await fetch(
          `${API_URL}/interviews/${accessToken}`,
          {
            method: 'GET',
            headers: { 
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`
            }
          }
        );

        if (!response.ok) {
          throw new Error('No se pudo cargar la entrevista');
        }

        const interviewData = await response.json();
        
        // Formatear datos como si vinieran de magic link
        setValidationResult({
          interview: interviewData,
          candidate: {
            full_name: 'Demo Usuario',
            email: 'demo@ejemplo.com'
          },
          is_direct_access: true
        });
        setEntrevistaData(interviewData);
        setCandidateData({
          full_name: 'Demo Usuario',
          email: 'demo@ejemplo.com'
        });
        
        setLoading(false);
        return;
      }

      // Validar respuesta del magic link
      if (!response.ok) {
        if (response.status === 410) {
          throw new Error('Este link ha expirado');
        } else {
          throw new Error('Error al validar el link de acceso');
        }
      }

      const data = await response.json();
      
      if (data.success) {
        setValidationResult(data.data);
        setEntrevistaData(data.data.interview);
        setCandidateData(data.data.candidate);
        
        // Si la entrevista ya estÃ¡ en progreso, cargar historial
        if (data.data.interview.status === 'in_progress') {
          setChatStarted(true);
          await cargarHistorial();
        } else if (data.data.interview.status === 'completed') {
          setCompleted(true);
        }
      }

    } catch (err) {
      setError(err.message);
      console.error('Error de validaciÃ³n:', err);
    } finally {
      setLoading(false);
    }
  };

  const cargarHistorial = async () => {
    try {
      const response = await fetch(
        `${API_URL}/public/interview/${entrevistaData?.id || validationResult?.interview?.id}/messages?access_token=${accessToken}`
      );
      
      if (response.ok) {
        const data = await response.json();
        if (data.success && data.messages) {
          const mensajesFormateados = data.messages.map(msg => ({
            tipo: msg.role === 'assistant' ? 'ia' : 'usuario',
            contenido: msg.content,
            timestamp: new Date(msg.timestamp || Date.now())
          }));
          setMensajes(mensajesFormateados);
        }
      }
    } catch (err) {
      console.error('Error cargando historial:', err);
    }
  };

  const iniciarEntrevista = async () => {
    try {
      setIsLoadingMessage(true);
      setChatError('');
      
      // Determinar si es acceso directo o magic link
      const isDirectAccess = validationResult?.is_direct_access;
      const authToken = localStorage.getItem('token');
      
      if (isDirectAccess && authToken) {
        // ACCESO DIRECTO - Usar endpoints normales con JWT
        const headers = {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authToken}`
        };
        
        // Iniciar la entrevista
        const startResponse = await fetch(`${API_URL}/interviews/${entrevistaData.id}/start`, {
          method: 'POST',
          headers,
          body: JSON.stringify({ initial_message: "Hola, estoy listo para comenzar" })
        });

        if (!startResponse.ok) {
          throw new Error('No se pudo iniciar la entrevista');
        }

        setChatStarted(true);

        // Agregar mensaje inicial de la IA
        setMensajes([{
          tipo: 'ia',
          contenido: '¡Hola! Bienvenido a tu entrevista. Cuéntame sobre tu experiencia profesional.',
          timestamp: new Date()
        }]);
      } else {
        // MAGIC LINK - Usar endpoints públicos
        const startResponse = await fetch(`${API_URL}/public/interview/${entrevistaData.id}/start`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ access_token: accessToken })
        });

        if (!startResponse.ok) {
          throw new Error('No se pudo iniciar la entrevista');
        }

        setChatStarted(true);

        // Generar primera pregunta
        const questionResponse = await fetch(`${API_URL}/public/interview/${entrevistaData.id}/generate-question`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ access_token: accessToken })
        });
        
        if (questionResponse.ok) {
          const data = await questionResponse.json();
          if (data.success && data.question) {
            setMensajes([{
              tipo: 'ia',
              contenido: data.question,
              timestamp: new Date()
            }]);
          }
        }
      }
      
    } catch (err) {
      setChatError('Error al iniciar: ' + err.message);
    } finally {
      setIsLoadingMessage(false);
    }
  };

  const enviarMensaje = async (e) => {
    e?.preventDefault();
    
    if (!mensajeActual.trim() || isLoadingMessage || completed) return;

    const textoEnviado = mensajeActual;
    
    try {
      setIsLoadingMessage(true);
      setChatError('');
      
      // Agregar mensaje del usuario
      setMensajes(prev => [...prev, {
        tipo: 'usuario',
        contenido: textoEnviado,
        timestamp: new Date()
      }]);
      setMensajeActual('');

      // Determinar si es acceso directo o magic link
      const isDirectAccess = validationResult?.is_direct_access;
      const authToken = localStorage.getItem('token');
      
      let response;
      
      if (isDirectAccess && authToken) {
        // ACCESO DIRECTO - Usar endpoint normal con JWT
        response = await fetch(`${API_URL}/interviews/${entrevistaData.id}/chat`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`
          },
          body: JSON.stringify({ message: textoEnviado })
        });
      } else {
        // MAGIC LINK - Usar endpoint público
        response = await fetch(`${API_URL}/public/interview/${entrevistaData.id}/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            access_token: accessToken,
            message: textoEnviado 
          })
        });
      }
      
      if (!response.ok) {
        throw new Error('Error al enviar mensaje');
      }

      const data = await response.json();
      
      if (data.success || data.message) {
        setMensajes(prev => [...prev, {
          tipo: 'ia',
          contenido: data.message || data.response,
          timestamp: new Date()
        }]);
      }
      
    } catch (err) {
      setChatError('Error al enviar mensaje: ' + err.message);
      setMensajes(prev => prev.slice(0, -1));
      setMensajeActual(textoEnviado);
    } finally {
      setIsLoadingMessage(false);
    }
  };

  const finalizarEntrevista = async () => {
    if (!confirm('¿Estás seguro de finalizar la entrevista?')) return;

    try {
      setIsLoadingMessage(true);
      
      // Determinar si es acceso directo o magic link
      const isDirectAccess = validationResult?.is_direct_access;
      const authToken = localStorage.getItem('token');
      
      let response;
      
      if (isDirectAccess && authToken) {
        // ACCESO DIRECTO - Usar endpoint normal con JWT
        response = await fetch(`${API_URL}/interviews/${entrevistaData.id}/finish`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`
          },
          body: JSON.stringify({ 
            finish_reason: 'completed'
          })
        });
      } else {
        // MAGIC LINK - Usar endpoint público
        response = await fetch(`${API_URL}/public/interview/${entrevistaData.id}/finish`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ 
            access_token: accessToken,
            finish_reason: 'completed'
          })
        });
      }

      if (response.ok) {
        setCompleted(true);
        if (timerRef.current) clearInterval(timerRef.current);
      }
    } catch (err) {
      setChatError('Error al finalizar: ' + err.message);
    } finally {
      setIsLoadingMessage(false);
    }
  };

  const formatTiempo = (segundos) => {
    const mins = Math.floor(segundos / 60);
    const secs = segundos % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  // ==================== RENDERS ====================

  // Loading
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <div className="text-center">
          <Loader2 className="w-16 h-16 text-purple-400 animate-spin mx-auto mb-4" />
          <p className="text-xl text-gray-300">Validando acceso...</p>
        </div>
      </div>
    );
  }

  // Error de validaciÃ³n
  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <div className="max-w-md w-full p-8 rounded-2xl bg-white/10 backdrop-blur-lg border border-white/20">
          <div className="text-center">
            <div className="w-16 h-16 rounded-full bg-red-500/20 flex items-center justify-center mx-auto mb-4">
              <XCircle className="w-10 h-10 text-red-400" />
            </div>
            <h2 className="text-2xl font-bold text-white mb-2">Acceso Denegado</h2>
            <p className="text-gray-300 mb-6">{error}</p>
            <div className="p-4 rounded-lg bg-yellow-500/10 border border-yellow-500/20">
              <p className="text-sm text-yellow-300">
                Si crees que esto es un error, por favor contacta al reclutador que te enviÃ³ el link.
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Entrevista completada
  if (completed) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
        <div className="max-w-md w-full p-8 rounded-2xl bg-white/10 backdrop-blur-lg border border-white/20 text-center">
          <div className="w-20 h-20 rounded-full bg-green-500/20 flex items-center justify-center mx-auto mb-6">
            <CheckCircle className="w-12 h-12 text-green-400" />
          </div>
          <h2 className="text-3xl font-bold text-white mb-4">Â¡Entrevista Completada!</h2>
          <p className="text-gray-300 mb-6">
            Gracias por completar la entrevista. El equipo de reclutamiento revisarÃ¡ tus respuestas pronto.
          </p>
          {duracion > 0 && (
            <div className="p-4 rounded-xl bg-white/5 border border-white/10 mb-6">
              <p className="text-sm text-gray-400">DuraciÃ³n total</p>
              <p className="text-2xl font-bold text-white">{formatTiempo(duracion)}</p>
            </div>
          )}
          <p className="text-sm text-gray-500">
            Puedes cerrar esta ventana de forma segura.
          </p>
        </div>
      </div>
    );
  }

  // Chat activo
  if (chatStarted) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex flex-col">
        {/* Header */}
        <div className="bg-white/10 backdrop-blur-lg border-b border-white/20 p-4">
          <div className="max-w-4xl mx-auto flex items-center justify-between">
            <div>
              <h1 className="text-xl font-bold text-white">{entrevistaData?.title || 'Entrevista'}</h1>
              <p className="text-sm text-gray-400">{entrevistaData?.position_applied || 'Calisto IA'}</p>
            </div>
            <div className="text-right">
              <div className="text-2xl font-bold text-purple-400">{formatTiempo(duracion)}</div>
              <p className="text-xs text-gray-400">En progreso</p>
            </div>
          </div>
        </div>

        {chatError && (
          <div className="max-w-4xl mx-auto w-full px-4 mt-4">
            <div className="bg-red-500/20 border border-red-500/30 rounded-xl p-4 flex items-start">
              <AlertCircle className="w-5 h-5 text-red-400 mr-3 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-red-300 text-sm">{chatError}</p>
                <button onClick={() => setChatError('')} className="text-red-400 hover:text-red-300 text-sm mt-1 underline">
                  Cerrar
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Chat */}
        <div className="flex-1 max-w-4xl mx-auto w-full p-4 flex flex-col">
          <div className="flex-1 rounded-2xl bg-white/5 backdrop-blur-lg border border-white/10 flex flex-col overflow-hidden">
            {/* Mensajes */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {mensajes.map((mensaje, index) => (
                <div key={index} className={`flex items-start gap-3 ${mensaje.tipo === 'usuario' ? 'flex-row-reverse' : ''}`}>
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                    mensaje.tipo === 'ia' 
                      ? 'bg-gradient-to-br from-purple-500 to-pink-500' 
                      : 'bg-gradient-to-br from-blue-500 to-cyan-500'
                  }`}>
                    {mensaje.tipo === 'ia' ? <Bot className="w-5 h-5 text-white" /> : <User className="w-5 h-5 text-white" />}
                  </div>
                  <div className={`flex-1 max-w-[75%] ${mensaje.tipo === 'usuario' ? 'text-right' : ''}`}>
                    <div className={`inline-block px-4 py-3 rounded-2xl ${
                      mensaje.tipo === 'ia' ? 'bg-white/10 text-white' : 'bg-purple-500 text-white'
                    }`}>
                      <p className="text-sm leading-relaxed whitespace-pre-wrap">{mensaje.contenido}</p>
                    </div>
                    <p className="text-xs text-gray-500 mt-1 px-2">
                      {mensaje.timestamp.toLocaleTimeString('es-CL', { hour: '2-digit', minute: '2-digit' })}
                    </p>
                  </div>
                </div>
              ))}

              {isLoadingMessage && (
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
                    <Bot className="w-5 h-5 text-white" />
                  </div>
                  <div className="bg-white/10 px-4 py-3 rounded-2xl">
                    <div className="flex gap-2">
                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <div className="border-t border-white/10 p-4">
              <form onSubmit={enviarMensaje} className="flex gap-3">
                <input
                  type="text"
                  value={mensajeActual}
                  onChange={(e) => setMensajeActual(e.target.value)}
                  placeholder="Escribe tu respuesta..."
                  className="flex-1 px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                  disabled={isLoadingMessage}
                />
                <button
                  type="submit"
                  disabled={!mensajeActual.trim() || isLoadingMessage}
                  className="px-6 py-3 rounded-xl bg-purple-500 text-white hover:bg-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Send className="w-5 h-5" />
                </button>
                <button
                  type="button"
                  onClick={finalizarEntrevista}
                  className="px-6 py-3 rounded-xl bg-red-500/20 text-red-400 hover:bg-red-500/30 border border-red-500/30 transition-colors"
                >
                  <StopCircle className="w-5 h-5" />
                </button>
              </form>
              <p className="text-xs text-gray-500 mt-2 text-center">
                Presiona Enter para enviar â€¢ Clic en â¹ para finalizar
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Vista de bienvenida (antes de iniciar)
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center p-4">
      <div className="max-w-2xl w-full">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-block p-4 rounded-2xl bg-gradient-to-br from-purple-500 to-pink-500 mb-4">
            <svg className="w-12 h-12 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <h1 className="text-4xl font-bold text-white mb-2">Calisto IA</h1>
          <p className="text-gray-400">Sistema de Entrevistas Inteligentes</p>
        </div>

        {/* Card Principal */}
        <div className="p-8 rounded-2xl bg-white/10 backdrop-blur-lg border border-white/20 shadow-2xl">
          {/* Badge de Acceso Validado */}
          <div className="flex items-center gap-3 p-4 rounded-xl bg-green-500/20 border border-green-500/30 mb-6">
            <CheckCircle className="w-6 h-6 text-green-400 flex-shrink-0" />
            <div>
              <p className="text-green-300 font-semibold">Acceso Validado</p>
              <p className="text-sm text-green-400/80">Tu link de entrevista es vÃ¡lido</p>
            </div>
          </div>

          {/* InformaciÃ³n */}
          <div className="space-y-6 mb-8">
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">{entrevistaData?.title || 'Entrevista'}</h2>
              {entrevistaData?.description && <p className="text-gray-300">{entrevistaData.description}</p>}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {candidateData && (
                <div className="p-4 rounded-xl bg-white/5 border border-white/10">
                  <div className="flex items-center gap-3 mb-2">
                    <User className="w-5 h-5 text-purple-400" />
                    <span className="text-sm font-medium text-gray-400">Candidato</span>
                  </div>
                  <p className="text-lg font-semibold text-white">{candidateData.full_name}</p>
                </div>
              )}

              {entrevistaData?.position_applied && (
                <div className="p-4 rounded-xl bg-white/5 border border-white/10">
                  <div className="flex items-center gap-3 mb-2">
                    <Briefcase className="w-5 h-5 text-purple-400" />
                    <span className="text-sm font-medium text-gray-400">PosiciÃ³n</span>
                  </div>
                  <p className="text-lg font-semibold text-white">{entrevistaData.position_applied}</p>
                </div>
              )}

              {entrevistaData?.estimated_duration && (
                <div className="p-4 rounded-xl bg-white/5 border border-white/10">
                  <div className="flex items-center gap-3 mb-2">
                    <Clock className="w-5 h-5 text-purple-400" />
                    <span className="text-sm font-medium text-gray-400">DuraciÃ³n</span>
                  </div>
                  <p className="text-lg font-semibold text-white">{entrevistaData.estimated_duration} minutos</p>
                </div>
              )}
            </div>
          </div>

          {/* Instrucciones */}
          <div className="p-4 rounded-xl bg-blue-500/10 border border-blue-500/20 mb-6">
            <h3 className="text-sm font-semibold text-blue-300 mb-2">ðŸ“‹ Instrucciones</h3>
            <ul className="text-sm text-blue-200 space-y-1">
              <li>â€¢ AsegÃºrate de estar en un lugar tranquilo</li>
              <li>â€¢ La entrevista serÃ¡ conversacional con IA</li>
              <li>â€¢ Responde con naturalidad y honestidad</li>
              <li>â€¢ Puedes finalizar en cualquier momento</li>
            </ul>
          </div>

          {/* BotÃ³n de Inicio */}
          <button
            onClick={iniciarEntrevista}
            disabled={isLoadingMessage}
            className="w-full py-4 rounded-xl bg-gradient-to-r from-purple-500 to-pink-500 text-white font-bold text-lg hover:from-purple-600 hover:to-pink-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl flex items-center justify-center gap-2"
          >
            {isLoadingMessage ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Iniciando...
              </>
            ) : (
              <>
                <MessageCircle className="w-5 h-5" />
                Comenzar Entrevista
              </>
            )}
          </button>

          {validationResult?.expires_at && (
            <div className="mt-6 pt-6 border-t border-white/10">
              <p className="text-xs text-gray-500 text-center">
                Este link expira el {new Date(validationResult.expires_at).toLocaleDateString('es-CL', {
                  day: 'numeric', month: 'long', year: 'numeric'
                })}
              </p>
            </div>
          )}
        </div>

        <div className="mt-6 p-4 rounded-xl bg-white/5 border border-white/10">
          <p className="text-xs text-gray-400 text-center">
            ðŸ”’ Tu privacidad es importante. Esta entrevista es confidencial.
          </p>
        </div>
      </div>
    </div>
  );
};

export default EntrevistaPublica;