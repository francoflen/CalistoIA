import React, { useState, useEffect } from 'react';
import { Link2, Users, Calendar, Copy, CheckCircle, AlertCircle, Loader, Download } from 'lucide-react';
import api from '../services/api';

const GestionEnlaces = () => {
  const [interviews, setInterviews] = useState([]);
  const [candidates, setCandidates] = useState([]);
  const [selectedInterview, setSelectedInterview] = useState('');
  const [selectedCandidates, setSelectedCandidates] = useState([]);
  const [expiresInDays, setExpiresInDays] = useState(7);
  const [generatedLinks, setGeneratedLinks] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [loadingData, setLoadingData] = useState(true);

  // Cargar entrevistas y candidatos al montar
  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoadingData(true);
    try {
      // Cargar entrevistas
      const interviewsResponse = await api.get('/interviews', {
        params: { page: 1, limit: 100 }
      });
      
      if (interviewsResponse.data.success) {
        setInterviews(interviewsResponse.data.data || []);
      }

      // Cargar candidatos
      const candidatesResponse = await api.get('/candidates', {
        params: { page: 1, limit: 100 }
      });
      
      if (candidatesResponse.data.success) {
        setCandidates(candidatesResponse.data.data || []);
      }
    } catch (err) {
      console.error('Error cargando datos:', err);
      setError('Error al cargar entrevistas y candidatos');
    } finally {
      setLoadingData(false);
    }
  };

  const toggleCandidateSelection = (candidateId) => {
    setSelectedCandidates(prev => {
      if (prev.includes(candidateId)) {
        return prev.filter(id => id !== candidateId);
      } else {
        return [...prev, candidateId];
      }
    });
  };

  const selectAllCandidates = () => {
    if (selectedCandidates.length === candidates.length) {
      setSelectedCandidates([]);
    } else {
      setSelectedCandidates(candidates.map(c => c.id));
    }
  };

  const generateLinks = async () => {
    if (!selectedInterview) {
      setError('Por favor selecciona una entrevista');
      return;
    }

    if (selectedCandidates.length === 0) {
      setError('Por favor selecciona al menos un candidato');
      return;
    }

    setIsLoading(true);
    setError('');
    
    try {
      const response = await api.post('/magic-links/bulk', {
        interview_id: selectedInterview,
        candidate_ids: selectedCandidates,
        expires_in_days: expiresInDays
      });

      if (response.data.success) {
        setGeneratedLinks(response.data.data.links || []);
        setError('');
      }
    } catch (err) {
      console.error('Error generando enlaces:', err);
      setError(err.response?.data?.detail || 'Error al generar enlaces');
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = async (text, index) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedIndex(index);
      setTimeout(() => setCopiedIndex(null), 2000);
    } catch (err) {
      console.error('Error copiando:', err);
    }
  };

  const copyAllLinks = async () => {
    const allLinks = generatedLinks.map(link => 
      `${link.candidate_name} (${link.candidate_email}): ${link.magic_link}`
    ).join('\n\n');
    
    try {
      await navigator.clipboard.writeText(allLinks);
      setCopiedIndex('all');
      setTimeout(() => setCopiedIndex(null), 2000);
    } catch (err) {
      console.error('Error copiando:', err);
    }
  };

  const exportLinks = () => {
    const csvContent = [
      ['Nombre', 'Email', 'Enlace de Acceso', 'Fecha de Expiración'].join(','),
      ...generatedLinks.map(link => [
        link.candidate_name,
        link.candidate_email,
        link.magic_link,
        new Date(link.expires_at).toLocaleString()
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `magic_links_${selectedInterview}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const selectedInterviewData = interviews.find(i => i.id === selectedInterview);

  if (loadingData) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="flex items-center gap-3">
          <Loader className="w-6 h-6 animate-spin text-blue-500" />
          <span className="text-gray-400">Cargando datos...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl 
                          flex items-center justify-center shadow-lg shadow-blue-500/30">
              <Link2 className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold gradient-text">Gestión de Enlaces Mágicos</h1>
              <p className="text-gray-400">Genera enlaces de acceso múltiples para tus entrevistas</p>
            </div>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 p-4 bg-red-500/10 border border-red-500/30 rounded-xl flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0" />
            <p className="text-red-400">{error}</p>
          </div>
        )}

        {/* Formulario de Generación */}
        <div className="glass-card p-6 mb-6">
          <h2 className="text-xl font-bold text-white mb-4">1. Seleccionar Entrevista</h2>
          
          {interviews.length === 0 ? (
            <p className="text-gray-400 mb-4">No hay entrevistas disponibles. Crea una primero.</p>
          ) : (
            <select
              value={selectedInterview}
              onChange={(e) => setSelectedInterview(e.target.value)}
              className="w-full px-4 py-3 bg-gray-800/50 border border-gray-700/50 rounded-lg
                       text-white focus:outline-none focus:border-blue-500 transition-colors mb-4"
            >
              <option value="">-- Selecciona una entrevista --</option>
              {interviews.map((interview) => (
                <option key={interview.id} value={interview.id}>
                  {interview.title} - {interview.job_position}
                </option>
              ))}
            </select>
          )}

          {selectedInterviewData && (
            <div className="p-4 bg-blue-500/10 border border-blue-500/30 rounded-lg mb-4">
              <p className="text-sm text-gray-300">
                <strong className="text-blue-400">Entrevista seleccionada:</strong> {selectedInterviewData.title}
              </p>
              <p className="text-sm text-gray-400">
                Puesto: {selectedInterviewData.job_position} | Tipo: {selectedInterviewData.type}
              </p>
            </div>
          )}

          {/* Días de expiración */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Días hasta expiración
            </label>
            <div className="flex items-center gap-4">
              <input
                type="number"
                min="1"
                max="30"
                value={expiresInDays}
                onChange={(e) => setExpiresInDays(parseInt(e.target.value))}
                className="w-24 px-4 py-2 bg-gray-800/50 border border-gray-700/50 rounded-lg
                         text-white focus:outline-none focus:border-blue-500"
              />
              <span className="text-gray-400 text-sm">
                Los enlaces expirarán el {new Date(Date.now() + expiresInDays * 24 * 60 * 60 * 1000).toLocaleDateString()}
              </span>
            </div>
          </div>

          <h2 className="text-xl font-bold text-white mb-4">2. Seleccionar Candidatos</h2>
          
          {candidates.length === 0 ? (
            <p className="text-gray-400 mb-4">No hay candidatos disponibles. Crea uno primero.</p>
          ) : (
            <>
              <div className="flex items-center justify-between mb-3">
                <button
                  onClick={selectAllCandidates}
                  className="text-sm text-blue-400 hover:text-blue-300 transition-colors"
                >
                  {selectedCandidates.length === candidates.length ? 'Deseleccionar todos' : 'Seleccionar todos'}
                </button>
                <span className="text-sm text-gray-400">
                  {selectedCandidates.length} de {candidates.length} seleccionados
                </span>
              </div>

              <div className="max-h-96 overflow-y-auto space-y-2 mb-6">
                {candidates.map((candidate) => (
                  <label
                    key={candidate.id}
                    className={`flex items-center gap-3 p-3 rounded-lg border cursor-pointer
                              transition-all ${
                      selectedCandidates.includes(candidate.id)
                        ? 'bg-blue-500/10 border-blue-500/50'
                        : 'bg-gray-800/30 border-gray-700/30 hover:bg-gray-800/50'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={selectedCandidates.includes(candidate.id)}
                      onChange={() => toggleCandidateSelection(candidate.id)}
                      className="w-5 h-5 rounded border-gray-600 text-blue-500 
                               focus:ring-2 focus:ring-blue-500/50"
                    />
                    <div className="flex-1">
                      <p className="text-white font-medium">{candidate.full_name}</p>
                      <p className="text-sm text-gray-400">{candidate.email}</p>
                    </div>
                  </label>
                ))}
              </div>
            </>
          )}

          <button
            onClick={generateLinks}
            disabled={!selectedInterview || selectedCandidates.length === 0 || isLoading}
            className="w-full py-3 px-6 bg-gradient-to-r from-blue-500 to-blue-600 
                     text-white font-medium rounded-lg hover:from-blue-600 hover:to-blue-700 
                     transition-all disabled:opacity-50 disabled:cursor-not-allowed
                     flex items-center justify-center gap-2 shadow-lg shadow-blue-500/30"
          >
            {isLoading ? (
              <>
                <Loader className="w-5 h-5 animate-spin" />
                Generando Enlaces...
              </>
            ) : (
              <>
                <Link2 className="w-5 h-5" />
                Generar Enlaces Mágicos
              </>
            )}
          </button>
        </div>

        {/* Enlaces Generados */}
        {generatedLinks.length > 0 && (
          <div className="glass-card p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold text-white">
                3. Enlaces Generados ({generatedLinks.length})
              </h2>
              <div className="flex gap-2">
                <button
                  onClick={exportLinks}
                  className="px-4 py-2 bg-green-500/20 text-green-400 rounded-lg
                           hover:bg-green-500/30 transition-all flex items-center gap-2
                           border border-green-500/30"
                >
                  <Download className="w-4 h-4" />
                  Exportar CSV
                </button>
                <button
                  onClick={copyAllLinks}
                  className="px-4 py-2 bg-blue-500/20 text-blue-400 rounded-lg
                           hover:bg-blue-500/30 transition-all flex items-center gap-2
                           border border-blue-500/30"
                >
                  {copiedIndex === 'all' ? (
                    <>
                      <CheckCircle className="w-4 h-4" />
                      ¡Copiado!
                    </>
                  ) : (
                    <>
                      <Copy className="w-4 h-4" />
                      Copiar Todos
                    </>
                  )}
                </button>
              </div>
            </div>

            <div className="space-y-3">
              {generatedLinks.map((link, index) => (
                <div
                  key={link.id}
                  className="p-4 bg-gray-800/50 border border-gray-700/50 rounded-lg
                           hover:border-blue-500/30 transition-all"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <Users className="w-4 h-4 text-blue-400" />
                        <p className="font-medium text-white">{link.candidate_name}</p>
                      </div>
                      <p className="text-sm text-gray-400 mb-2">{link.candidate_email}</p>
                      <div className="flex items-center gap-2 text-xs text-gray-500 mb-2">
                        <Calendar className="w-3 h-3" />
                        Expira: {new Date(link.expires_at).toLocaleString()}
                      </div>
                      <div className="p-2 bg-gray-900/50 rounded border border-gray-700/30 font-mono text-sm text-gray-300 break-all">
                        {link.magic_link}
                      </div>
                    </div>
                    <button
                      onClick={() => copyToClipboard(link.magic_link, index)}
                      className="px-4 py-2 bg-blue-500/20 text-blue-400 rounded-lg
                               hover:bg-blue-500/30 transition-all flex items-center gap-2
                               border border-blue-500/30 shrink-0"
                    >
                      {copiedIndex === index ? (
                        <>
                          <CheckCircle className="w-4 h-4" />
                          ¡Copiado!
                        </>
                      ) : (
                        <>
                          <Copy className="w-4 h-4" />
                          Copiar
                        </>
                      )}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default GestionEnlaces;