import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { UserPlus, Briefcase, Mail, Phone, AlertCircle, User } from 'lucide-react';
import { entrevistasAPI, candidatosAPI, perfilesAPI } from '../services/api';

const NuevaEntrevista = () => {
  const navigate = useNavigate();
  const [candidatos, setCandidatos] = useState([]);
  const [perfiles, setPerfiles] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [loadingData, setLoadingData] = useState(true);
  const [error, setError] = useState('');
  
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    interview_type: 'mixed',
    estimated_duration: 30,
    candidate_id: '',
    candidate_name: '',
    position_applied: ''
  });

  const [mostrarFormCandidato, setMostrarFormCandidato] = useState(false);
  const [nuevoCandidato, setNuevoCandidato] = useState({
    full_name: '',
    email: '',
    phone: '',
    current_position: '',
    notes: ''
  });

  useEffect(() => {
    cargarDatos();
  }, []);

  const cargarDatos = async () => {
    try {
      setLoadingData(true);
      
      // Cargar candidatos
      const candidatosResponse = await candidatosAPI.listar({ limit: 100 });
      if (candidatosResponse.success) {
        setCandidatos(candidatosResponse.data || []);
      }

      // Cargar perfiles
      const perfilesResponse = await perfilesAPI.listar();
      if (perfilesResponse.success) {
        setPerfiles(perfilesResponse.data || []);
      }
    } catch (err) {
      console.error('Error cargando datos:', err);
    } finally {
      setLoadingData(false);
    }
  };

  const handleCrearCandidatoRapido = async () => {
    try {
      if (!nuevoCandidato.full_name || !nuevoCandidato.email) {
        alert('Por favor completa nombre y email del candidato');
        return;
      }

      const response = await candidatosAPI.crear(nuevoCandidato);
      
      // Agregar a la lista
      setCandidatos([response, ...candidatos]);
      
      // Seleccionar el nuevo candidato
      setFormData({
        ...formData,
        candidate_id: response.id,
        candidate_name: response.full_name
      });

      // Limpiar y ocultar formulario
      setNuevoCandidato({
        full_name: '',
        email: '',
        phone: '',
        current_position: '',
        notes: ''
      });
      setMostrarFormCandidato(false);
      
    } catch (err) {
      alert('Error al crear candidato: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      // Validaciones
      if (!formData.title) {
        throw new Error('El título de la entrevista es requerido');
      }

      // Crear entrevista
      const entrevistaData = {
        title: formData.title,
        description: formData.description || '',
        interview_type: formData.interview_type,
        estimated_duration: parseInt(formData.estimated_duration),
        candidate_id: formData.candidate_id || null,
        candidate_name: formData.candidate_name || 'Sin especificar',
        position_applied: formData.position_applied || 'Sin especificar'
      };

      const response = await entrevistasAPI.crear(entrevistaData);

      // Redirigir a la entrevista creada
      navigate(`/entrevista/${response.id}`);
      
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Error al crear la entrevista');
    } finally {
      setIsLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));

    // Si selecciona un candidato, auto-llenar nombre
    if (name === 'candidate_id' && value) {
      const candidato = candidatos.find(c => c.id === value);
      if (candidato) {
        setFormData(prev => ({
          ...prev,
          candidate_name: candidato.full_name,
          position_applied: candidato.current_position || prev.position_applied
        }));
      }
    }
  };

  if (loadingData) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 flex items-center">
          <UserPlus className="w-8 h-8 mr-3 text-primary" />
          Nueva Entrevista
        </h1>
        <p className="text-gray-600 mt-2">
          Crea una nueva sesión de entrevista conversacional con IA
        </p>
      </div>

      {error && (
        <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4 flex items-start">
          <AlertCircle className="w-5 h-5 text-red-600 mr-3 flex-shrink-0 mt-0.5" />
          <p className="text-red-800 text-sm">{error}</p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Información Básica */}
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
            <Briefcase className="w-5 h-5 mr-2" />
            Información de la Entrevista
          </h2>
          
          <div className="space-y-4">
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                Título de la Entrevista *
              </label>
              <input
                id="title"
                name="title"
                type="text"
                required
                className="input-field"
                placeholder="Ej: Entrevista Desarrollador Senior"
                value={formData.title}
                onChange={handleChange}
              />
            </div>

            <div>
              <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
                Descripción (Opcional)
              </label>
              <textarea
                id="description"
                name="description"
                rows="3"
                className="input-field"
                placeholder="Describe el propósito de esta entrevista..."
                value={formData.description}
                onChange={handleChange}
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="interview_type" className="block text-sm font-medium text-gray-700 mb-2">
                  Tipo de Entrevista
                </label>
                <select
                  id="interview_type"
                  name="interview_type"
                  className="input-field"
                  value={formData.interview_type}
                  onChange={handleChange}
                >
                  <option value="technical">Técnica</option>
                  <option value="behavioral">Conductual</option>
                  <option value="mixed">Mixta (Recomendado)</option>
                </select>
              </div>

              <div>
                <label htmlFor="estimated_duration" className="block text-sm font-medium text-gray-700 mb-2">
                  Duración Estimada (minutos)
                </label>
                <input
                  id="estimated_duration"
                  name="estimated_duration"
                  type="number"
                  min="5"
                  max="180"
                  className="input-field"
                  value={formData.estimated_duration}
                  onChange={handleChange}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Selección de Candidato */}
        <div className="card">
          <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
            <User className="w-5 h-5 mr-2" />
            Candidato
          </h2>

          <div className="space-y-4">
            {/* Selector de candidato existente */}
            <div>
              <label htmlFor="candidate_id" className="block text-sm font-medium text-gray-700 mb-2">
                Seleccionar Candidato Existente
              </label>
              <select
                id="candidate_id"
                name="candidate_id"
                className="input-field"
                value={formData.candidate_id}
                onChange={handleChange}
              >
                <option value="">-- Sin candidato asociado --</option>
                {candidatos.map((candidato) => (
                  <option key={candidato.id} value={candidato.id}>
                    {candidato.full_name} - {candidato.email}
                  </option>
                ))}
              </select>
            </div>

            {/* Botón para crear candidato rápido */}
            <button
              type="button"
              onClick={() => setMostrarFormCandidato(!mostrarFormCandidato)}
              className="text-primary hover:underline text-sm font-medium"
            >
              {mostrarFormCandidato ? '- Ocultar formulario' : '+ Crear candidato nuevo'}
            </button>

            {/* Formulario rápido de candidato */}
            {mostrarFormCandidato && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 space-y-3">
                <h3 className="font-semibold text-gray-900">Crear Candidato Rápido</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <input
                    type="text"
                    className="input-field"
                    placeholder="Nombre completo *"
                    value={nuevoCandidato.full_name}
                    onChange={(e) => setNuevoCandidato({...nuevoCandidato, full_name: e.target.value})}
                  />
                  <input
                    type="email"
                    className="input-field"
                    placeholder="Email *"
                    value={nuevoCandidato.email}
                    onChange={(e) => setNuevoCandidato({...nuevoCandidato, email: e.target.value})}
                  />
                  <input
                    type="tel"
                    className="input-field"
                    placeholder="Teléfono"
                    value={nuevoCandidato.phone}
                    onChange={(e) => setNuevoCandidato({...nuevoCandidato, phone: e.target.value})}
                  />
                  <input
                    type="text"
                    className="input-field"
                    placeholder="Posición actual"
                    value={nuevoCandidato.current_position}
                    onChange={(e) => setNuevoCandidato({...nuevoCandidato, current_position: e.target.value})}
                  />
                </div>
                <button
                  type="button"
                  onClick={handleCrearCandidatoRapido}
                  className="btn-primary text-sm"
                >
                  Crear y Seleccionar
                </button>
              </div>
            )}

            {/* Campos manuales si no hay candidato */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="candidate_name" className="block text-sm font-medium text-gray-700 mb-2">
                  Nombre del Candidato
                </label>
                <input
                  id="candidate_name"
                  name="candidate_name"
                  type="text"
                  className="input-field"
                  placeholder="Nombre completo"
                  value={formData.candidate_name}
                  onChange={handleChange}
                  disabled={!!formData.candidate_id}
                />
              </div>

              <div>
                <label htmlFor="position_applied" className="block text-sm font-medium text-gray-700 mb-2">
                  Puesto que Aplica
                </label>
                <input
                  id="position_applied"
                  name="position_applied"
                  type="text"
                  className="input-field"
                  placeholder="Ej: Desarrollador Senior"
                  value={formData.position_applied}
                  onChange={handleChange}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Información del Proceso */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-2">¿Cómo funciona la entrevista?</h3>
          <ul className="space-y-2 text-sm text-blue-800">
            <li className="flex items-start">
              <span className="mr-2">1.</span>
              <span>Se creará una sesión de entrevista única</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">2.</span>
              <span>La IA conversacional de Calisto generará preguntas adaptativas</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">3.</span>
              <span>El candidato responderá a través de chat en tiempo real</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">4.</span>
              <span>Se generará un análisis completo al finalizar</span>
            </li>
          </ul>
        </div>

        {/* Botones */}
        <div className="flex gap-4">
          <button
            type="button"
            onClick={() => navigate('/')}
            className="btn-secondary flex-1"
            disabled={isLoading}
          >
            Cancelar
          </button>
          <button
            type="submit"
            className="btn-primary flex-1"
            disabled={isLoading}
          >
            {isLoading ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                Creando...
              </>
            ) : (
              <>
                <UserPlus className="w-5 h-5 mr-2" />
                Crear Entrevista
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
};

export default NuevaEntrevista;
