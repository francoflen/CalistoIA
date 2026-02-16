import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Send, StopCircle, AlertCircle, Loader, MessageCircle, User, Bot, Mic, MicOff, Volume2 } from 'lucide-react';
import { entrevistasAPI, chatAPI } from '../services/api';

const EntrevistaActiva = () => {
  const { sesionId } = useParams();
  const navigate = useNavigate();
  
  const [mensajes, setMensajes] = useState([]);
  const [mensajeActual, setMensajeActual] = useState('');
  const [interview, setInterview] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isLoadingMessage, setIsLoadingMessage] = useState(false);
  const [error, setError] = useState('');
  const [duracion, setDuracion] = useState(0);
  const [started, setStarted] = useState(false);
  
  // Estados para transcripción de voz
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [microphoneSupported, setMicrophoneSupported] = useState(true);
  
  const messagesEndRef = useRef(null);
  const timerRef = useRef(null);
  const recognitionRef = useRef(null);

  // Inicializar Web Speech API
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      
      // Configuración
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'es-ES'; // Español
      recognitionRef.current.maxAlternatives = 1;

      // Event handlers
      recognitionRef.current.onstart = () => {
        console.log('[OK] Grabación iniciada');
        setIsRecording(true);
        setIsTranscribing(false);
      };

      recognitionRef.current.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += transcript;
          } else {
            interimTranscript += transcript;
          }
        }

        // Mostrar transcripción en tiempo real
        if (finalTranscript) {
          setTranscript(finalTranscript);
          setMensajeActual(prev => prev + ' ' + finalTranscript);
          setIsTranscribing(false);
        } else if (interimTranscript) {
          setTranscript(interimTranscript);
          setIsTranscribing(true);
        }
      };

      recognitionRef.current.onerror = (event) => {
        console.error('[ERROR] Error de reconocimiento:', event.error);
        setIsRecording(false);
        setIsTranscribing(false);
        
        if (event.error === 'not-allowed' || event.error === 'permission-denied') {
          setError('Permiso de micrófono denegado. Por favor, habilita el micrófono en tu navegador.');
        } else if (event.error === 'no-speech') {
          setError('No se detectó habla. Intenta de nuevo.');
        } else {
          setError('Error al transcribir: ' + event.error);
        }
      };

      recognitionRef.current.onend = () => {
        console.log('[INFO] Grabación finalizada');
        setIsRecording(false);
        setIsTranscribing(false);
        setTranscript('');
      };

    } else {
      console.warn('[WARNING] Web Speech API no soportada');
      setMicrophoneSupported(false);
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, []);

  useEffect(() => {
    cargarEntrevista();
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [sesionId]);

  useEffect(() => {
    scrollToBottom();
  }, [mensajes]);

  useEffect(() => {
    if (started) {
      timerRef.current = setInterval(() => {
        setDuracion(prev => prev + 1);
      }, 1000);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [started]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const cargarEntrevista = async () => {
    try {
      setIsLoading(true);
      const data = await entrevistasAPI.obtener(sesionId);
      setInterview(data);

      if (data.status === 'in_progress') {
        setStarted(true);
        await cargarHistorial();
      }
      
    } catch (err) {
      setError('Error al cargar la entrevista: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsLoading(false);
    }
  };

  const cargarHistorial = async () => {
    try {
      const response = await chatAPI.obtenerHistorial(sesionId);
      if (response.success && response.messages) {
        const mensajesFormateados = response.messages.map(msg => ({
          tipo: msg.role === 'assistant' ? 'ia' : 'usuario',
          contenido: msg.content,
          timestamp: new Date(msg.timestamp || Date.now())
        }));
        setMensajes(mensajesFormateados);
      }
    } catch (err) {
      console.error('Error cargando historial:', err);
    }
  };

  const iniciarEntrevista = async () => {
    try {
      setIsLoadingMessage(true);
      await entrevistasAPI.iniciar(sesionId);
      setStarted(true);

      const response = await chatAPI.generarPregunta(sesionId);
      
      if (response.success && response.question) {
        setMensajes([{
          tipo: 'ia',
          contenido: response.question,
          timestamp: new Date()
        }]);
      }
      
    } catch (err) {
      setError('Error al iniciar: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsLoadingMessage(false);
    }
  };

  const toggleRecording = () => {
    if (!recognitionRef.current) {
      setError('Reconocimiento de voz no disponible en este navegador');
      return;
    }

    if (isRecording) {
      // Detener grabación
      recognitionRef.current.stop();
    } else {
      // Iniciar grabación
      setTranscript('');
      setError('');
      try {
        recognitionRef.current.start();
      } catch (err) {
        console.error('[ERROR] Error al iniciar grabación:', err);
        setError('Error al iniciar el micrófono. Verifica los permisos.');
      }
    }
  };

  const enviarMensaje = async (e) => {
    e?.preventDefault();
    
    if (!mensajeActual.trim() || isLoadingMessage) return;

    // Detener grabación si está activa
    if (isRecording && recognitionRef.current) {
      recognitionRef.current.stop();
    }

    const FALLBACK_RESPONSES = [
      "Interesante experiencia. ¿Podrías profundizar más en ese aspecto?",
      "Entiendo. Cuéntame más sobre los desafíos que enfrentaste.",
      "Eso suena complejo. ¿Cómo abordaste la solución?",
      "Muy bien. ¿Y qué aprendiste de esa situación?",
      "Gracias por compartir. ¿Cómo aplicarías ese conocimiento aquí?"
    ];

    const getFallbackResponse = () => {
      return FALLBACK_RESPONSES[Math.floor(Math.random() * FALLBACK_RESPONSES.length)];
    };

    try {
      setIsLoadingMessage(true);
      
      // Agregar mensaje del usuario
      const mensajeUsuario = {
        tipo: 'usuario',
        contenido: mensajeActual,
        timestamp: new Date()
      };
      setMensajes(prev => [...prev, mensajeUsuario]);
      setMensajeActual('');

      // Enviar al backend y obtener respuesta
      const response = await chatAPI.enviarMensaje(sesionId, mensajeActual);
      
      if (response.success) {
        // Agregar respuesta de la IA
        const mensajeIA = {
          tipo: 'ia',
          contenido: response.message || response.response,
          timestamp: new Date()
        };
        setMensajes(prev => [...prev, mensajeIA]);
      }
      
    } catch (err) {
      console.error('Error al enviar mensaje:', err);
      
      // MODO FALLBACK
      const fallbackMessage = {
        tipo: 'ia',
        contenido: getFallbackResponse(),
        timestamp: new Date()
      };
      setMensajes(prev => [...prev, fallbackMessage]);
      console.log('[WARNING] Usando respuesta fallback para demo');
      
      setError('Error al enviar mensaje: ' + err.message);
      
    } finally {
      setIsLoadingMessage(false);
    }
  };

  const finalizarEntrevista = async () => {
    if (!confirm('¿Estás seguro de finalizar la entrevista?')) return;

    try {
      setIsLoading(true);
      await entrevistasAPI.finalizar(sesionId, {
        finish_reason: 'completed',
        user_feedback: 'Entrevista completada'
      });
      navigate(`/resultados/${sesionId}`);
    } catch (err) {
      setError('Error al finalizar: ' + (err.response?.data?.detail || err.message));
      setIsLoading(false);
    }
  };

  const formatTiempo = (segundos) => {
    const mins = Math.floor(segundos / 60);
    const secs = segundos % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <Loader className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
          <p className="text-gray-400">Cargando entrevista...</p>
        </div>
      </div>
    );
  }

  if (!interview) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-6">
          <AlertCircle className="w-6 h-6 text-red-400 mb-2" />
          <h3 className="text-lg font-semibold text-red-300">Entrevista no encontrada</h3>
          <p className="text-red-200">No se pudo cargar la información de la entrevista.</p>
          <button onClick={() => navigate('/')} className="btn-primary mt-4">
            Volver al Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4">
      {/* Header Mejorado */}
      <div className="bg-gradient-to-r from-gray-800/80 to-gray-900/80 backdrop-blur-xl rounded-2xl shadow-2xl p-6 mb-6 border border-gray-700/50">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></div>
              <h1 className="text-2xl font-bold text-white">{interview.title}</h1>
            </div>
            <p className="text-gray-400 flex items-center gap-2">
              <User className="w-4 h-4" />
              {interview.candidate_name || 'Franco Cea'} - {interview.position_applied || 'Estudiante'}
            </p>
          </div>
          <div className="text-right bg-blue-500/10 px-6 py-4 rounded-xl border border-blue-500/30">
            <div className="text-4xl font-bold text-blue-400 mb-1">{formatTiempo(duracion)}</div>
            <p className="text-sm text-blue-300 font-medium">
              {started ? 'En progreso' : 'Sin iniciar'}
            </p>
          </div>
        </div>
      </div>

      {error && (
        <div className="mb-6 bg-red-500/10 border border-red-500/30 rounded-xl p-4 flex items-start backdrop-blur-sm animate-slideInUp">
          <AlertCircle className="w-5 h-5 text-red-400 mr-3 flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="text-red-300 text-sm">{error}</p>
            <button 
              onClick={() => setError('')}
              className="text-red-400 hover:text-red-300 text-sm mt-1 underline"
            >
              Cerrar
            </button>
          </div>
        </div>
      )}

      {/* Chat Container Mejorado */}
      <div className="bg-gradient-to-br from-gray-800/60 to-gray-900/60 backdrop-blur-xl rounded-2xl shadow-2xl border border-gray-700/50 overflow-hidden">
        {!started ? (
          // Vista previa
          <div className="h-[650px] flex items-center justify-center p-8">
            <div className="text-center max-w-lg w-full">
              <div className="bg-blue-500/10 w-24 h-24 rounded-full flex items-center justify-center mx-auto mb-6 border-2 border-blue-500/30">
                <MessageCircle className="w-12 h-12 text-blue-400" />
              </div>
              <h2 className="text-3xl font-bold text-white mb-3">
                Entrevista Lista
              </h2>
              <p className="text-gray-400 mb-8 text-lg">
                Haz clic en el botón para comenzar la entrevista conversacional con IA
              </p>
              
              <div className="bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/30 rounded-xl p-6 mb-8 text-left">
                <div className="flex items-center gap-2 mb-4">
                  <Volume2 className="w-5 h-5 text-blue-400" />
                  <h3 className="font-semibold text-blue-300 text-lg">Instrucciones:</h3>
                </div>
                <ul className="space-y-3 text-sm text-gray-300">
                  <li className="flex items-start gap-2">
                    <span className="text-blue-400 mt-0.5">•</span>
                    <span>Responde de forma natural y honesta</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-blue-400 mt-0.5">•</span>
                    <span>Puedes escribir o usar el micrófono 🎤</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-blue-400 mt-0.5">•</span>
                    <span>La IA adaptará las preguntas según tus respuestas</span>
                  </li>
                  <li className="flex items-start gap-2">
                    <span className="text-blue-400 mt-0.5">•</span>
                    <span>Se generará un reporte MONET completo al terminar</span>
                  </li>
                </ul>
              </div>
              
              <button
                onClick={iniciarEntrevista}
                disabled={isLoadingMessage}
                className="inline-flex items-center justify-center bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white font-semibold text-lg px-10 py-4 rounded-xl transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-blue-500/30 hover:shadow-xl hover:shadow-blue-500/40 transform hover:-translate-y-0.5"
              >
                {isLoadingMessage ? (
                  <>
                    <Loader className="w-6 h-6 mr-2 animate-spin" />
                    Iniciando...
                  </>
                ) : (
                  <>
                    <MessageCircle className="w-6 h-6 mr-2" />
                    Iniciar Entrevista
                  </>
                )}
              </button>
            </div>
          </div>
        ) : (
          <>
            {/* Mensajes Mejorados */}
            <div className="h-[550px] overflow-y-auto p-6 space-y-4 custom-scrollbar">
              {mensajes.length === 0 && (
                <div className="text-center text-gray-500 py-12">
                  <MessageCircle className="w-12 h-12 mx-auto mb-2 opacity-50" />
                  <p>No hay mensajes aún</p>
                </div>
              )}
              
              {mensajes.map((mensaje, index) => (
                <div
                  key={index}
                  className={`flex items-start gap-3 animate-slideInUp ${
                    mensaje.tipo === 'usuario' ? 'flex-row-reverse' : ''
                  }`}
                  style={{ animationDelay: `${index * 50}ms` }}
                >
                  {/* Avatar Mejorado */}
                  <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center shadow-lg ${
                    mensaje.tipo === 'ia' 
                      ? 'bg-gradient-to-br from-blue-600 to-blue-700 ring-2 ring-blue-500/30' 
                      : 'bg-gradient-to-br from-green-600 to-emerald-600 ring-2 ring-green-500/30'
                  }`}>
                    {mensaje.tipo === 'ia' ? <Bot className="w-5 h-5 text-white" /> : <User className="w-5 h-5 text-white" />}
                  </div>

                  {/* Burbuja de Mensaje Mejorada */}
                  <div className={`flex-1 max-w-[75%] ${
                    mensaje.tipo === 'usuario' ? 'text-right' : ''
                  }`}>
                    <div className={`inline-block px-5 py-3 rounded-2xl shadow-lg backdrop-blur-sm ${
                      mensaje.tipo === 'ia'
                        ? 'bg-gradient-to-br from-gray-700/90 to-gray-800/90 text-gray-100 border border-gray-600/30'
                        : 'bg-gradient-to-br from-blue-600 to-blue-700 text-white border border-blue-500/30'
                    }`}>
                      <p className="text-sm leading-relaxed whitespace-pre-wrap">
                        {mensaje.contenido}
                      </p>
                    </div>
                    <p className="text-xs text-gray-500 mt-1.5 px-2 flex items-center gap-1">
                      {mensaje.timestamp.toLocaleTimeString('es-CL', {
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </p>
                  </div>
                </div>
              ))}

              {/* Indicador de carga mejorado */}
              {isLoadingMessage && (
                <div className="flex items-start gap-3 animate-fadeIn">
                  <div className="flex-shrink-0 w-10 h-10 rounded-full bg-gradient-to-br from-blue-600 to-blue-700 flex items-center justify-center shadow-lg ring-2 ring-blue-500/30">
                    <Bot className="w-5 h-5 text-white" />
                  </div>
                  <div className="bg-gradient-to-br from-gray-700/90 to-gray-800/90 px-5 py-3 rounded-2xl shadow-lg border border-gray-600/30">
                    <div className="flex gap-2">
                      <div className="w-2.5 h-2.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2.5 h-2.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2.5 h-2.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Input Mejorado con Transcripción */}
            <div className="border-t border-gray-700/50 p-5 bg-gray-800/40 backdrop-blur-sm">
              {/* Indicador de transcripción en tiempo real */}
              {(isRecording || isTranscribing) && (
                <div className="mb-3 bg-blue-500/10 border border-blue-500/30 rounded-lg px-4 py-2 flex items-center gap-3 animate-slideInUp">
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
                    <span className="text-sm font-medium text-blue-300">
                      {isRecording ? 'Escuchando...' : 'Transcribiendo...'}
                    </span>
                  </div>
                  {transcript && (
                    <span className="text-sm text-gray-400 italic">"{transcript}"</span>
                  )}
                </div>
              )}

              <form onSubmit={enviarMensaje} className="flex gap-3">
                {/* Campo de texto mejorado */}
                <div className="flex-1 relative">
                  <input
                    type="text"
                    value={mensajeActual}
                    onChange={(e) => setMensajeActual(e.target.value)}
                    placeholder={isRecording ? "Hablando..." : "Escribe o usa el micrófono..."}
                    className="w-full px-5 py-3.5 rounded-xl bg-gray-700/50 border border-gray-600/50 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all backdrop-blur-sm"
                    disabled={isLoadingMessage || isRecording}
                  />
                </div>

                {/* Botón de Micrófono */}
                {microphoneSupported && (
                  <button
                    type="button"
                    onClick={toggleRecording}
                    disabled={isLoadingMessage}
                    className={`px-4 py-3.5 rounded-xl font-medium transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 ${
                      isRecording
                        ? 'bg-red-500 hover:bg-red-600 text-white shadow-lg shadow-red-500/30 animate-pulse'
                        : 'bg-gray-700/50 hover:bg-gray-600/50 text-gray-300 border border-gray-600/50'
                    }`}
                    title={isRecording ? 'Detener grabación' : 'Iniciar grabación'}
                  >
                    {isRecording ? (
                      <>
                        <MicOff className="w-5 h-5" />
                        <span className="text-sm">Detener</span>
                      </>
                    ) : (
                      <Mic className="w-5 h-5" />
                    )}
                  </button>
                )}

                {/* Botón de Enviar */}
                <button
                  type="submit"
                  disabled={!mensajeActual.trim() || isLoadingMessage || isRecording}
                  className="px-6 py-3.5 rounded-xl bg-gradient-to-r from-blue-600 to-blue-700 text-white hover:from-blue-700 hover:to-blue-800 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-300 shadow-lg shadow-blue-500/20 hover:shadow-xl hover:shadow-blue-500/30"
                  title="Enviar mensaje"
                >
                  <Send className="w-5 h-5" />
                </button>

                {/* Botón de Finalizar */}
                <button
                  type="button"
                  onClick={finalizarEntrevista}
                  className="px-6 py-3.5 rounded-xl bg-red-500/10 text-red-400 hover:bg-red-500/20 border border-red-500/30 transition-all duration-300 shadow-lg hover:shadow-red-500/20"
                  title="Finalizar entrevista"
                >
                  <StopCircle className="w-5 h-5" />
                </button>
              </form>

              {/* Ayuda mejorada */}
              <div className="mt-3 flex items-center justify-between text-xs text-gray-500">
                <p>Presiona <kbd className="px-2 py-0.5 bg-gray-700 rounded text-gray-300">Enter</kbd> para enviar</p>
                {microphoneSupported && (
                  <p className="flex items-center gap-1">
                    <Mic className="w-3 h-3" />
                    Usa el micrófono para transcribir voz
                  </p>
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default EntrevistaActiva;