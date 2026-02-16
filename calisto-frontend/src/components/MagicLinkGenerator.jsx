import React, { useState, useEffect } from 'react';
import { Copy, Check, ExternalLink, Clock, Shield, Trash2, RefreshCw } from 'lucide-react';

const MagicLinkGenerator = ({ interviewId, onLinkCreated }) => {
  const [magicLink, setMagicLink] = useState(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState(null);
  const [expiryDays, setExpiryDays] = useState(7);
  const [existingLinks, setExistingLinks] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

  // Cargar links existentes al montar
  useEffect(() => {
    if (interviewId) {
      loadExistingLinks();
    }
  }, [interviewId]);

  const loadExistingLinks = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(
        `http://localhost:8000/interviews/${interviewId}/magic-links`,
        {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (response.ok) {
        const data = await response.json();
        setExistingLinks(data.data || []);
        
        // Si hay un link activo, usarlo
        const activeLink = data.data.find(link => 
          link.is_active && new Date(link.expires_at) > new Date()
        );
        
        if (activeLink) {
          setMagicLink(activeLink);
        }
      }
    } catch (err) {
      console.error('Error al cargar links existentes:', err);
    }
  };

  const generateMagicLink = async () => {
    setLoading(true);
    setError(null);

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(
        `http://localhost:8000/interviews/${interviewId}/magic-link?expires_in_days=${expiryDays}`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      );

      if (!response.ok) {
        throw new Error('Error al generar magic link');
      }

      const data = await response.json();
      setMagicLink(data.data);
      
      if (onLinkCreated) {
        onLinkCreated(data.data);
      }

      // Recargar links existentes
      await loadExistingLinks();

    } catch (err) {
      setError(err.message);
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Error al copiar:', err);
    }
  };

  const revokeLink = async (linkId) => {
    if (!confirm('¿Estás seguro de que deseas revocar este link?')) {
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(
        `http://localhost:8000/magic-links/${linkId}`,
        {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (response.ok) {
        await loadExistingLinks();
        if (magicLink && magicLink.link_id === linkId) {
          setMagicLink(null);
        }
      }
    } catch (err) {
      console.error('Error al revocar link:', err);
    }
  };

  const formatExpiryDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diff = date - now;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));
    
    if (days < 0) return 'Expirado';
    if (days === 0) return 'Expira hoy';
    if (days === 1) return 'Expira mañana';
    return `Expira en ${days} días`;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
            <ExternalLink className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-xl font-bold text-gray-200">Magic Link</h3>
            <p className="text-sm text-gray-400">Acceso directo sin autenticación</p>
          </div>
        </div>

        {existingLinks.length > 0 && (
          <button
            onClick={() => setShowHistory(!showHistory)}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 transition-all"
          >
            <Clock className="w-4 h-4" />
            <span className="text-sm">Historial ({existingLinks.length})</span>
          </button>
        )}
      </div>

      {/* Generador de Link */}
      {!magicLink && (
        <div className="p-6 rounded-xl bg-gradient-to-br from-white/5 to-white/10 backdrop-blur-lg border border-white/10">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Duración del link
              </label>
              <select
                value={expiryDays}
                onChange={(e) => setExpiryDays(Number(e.target.value))}
                className="w-full px-4 py-3 rounded-lg bg-black/20 border border-white/10 text-white focus:outline-none focus:border-purple-500 transition-all"
              >
                <option value={1}>1 día</option>
                <option value={3}>3 días</option>
                <option value={7}>7 días (recomendado)</option>
                <option value={14}>14 días</option>
                <option value={30}>30 días</option>
              </select>
            </div>

            <button
              onClick={generateMagicLink}
              disabled={loading}
              className="w-full px-6 py-3 rounded-lg bg-gradient-to-r from-purple-500 to-pink-500 text-white font-medium hover:from-purple-600 hover:to-pink-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <RefreshCw className="w-5 h-5 animate-spin" />
                  Generando...
                </>
              ) : (
                <>
                  <ExternalLink className="w-5 h-5" />
                  Generar Magic Link
                </>
              )}
            </button>
          </div>
        </div>
      )}

      {/* Link Generado */}
      {magicLink && (
        <div className="p-6 rounded-xl bg-gradient-to-br from-purple-500/10 to-pink-500/10 backdrop-blur-lg border border-purple-500/20">
          <div className="space-y-4">
            {/* Info del Link */}
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-3">
                <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center flex-shrink-0">
                  <Check className="w-5 h-5 text-green-400" />
                </div>
                <div>
                  <h4 className="text-lg font-semibold text-white">Link Activo</h4>
                  <p className="text-sm text-gray-300 mt-1">
                    {formatExpiryDate(magicLink.expires_at)}
                  </p>
                </div>
              </div>

              <button
                onClick={() => revokeLink(magicLink.link_id || magicLink.id)}
                className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 transition-all"
                title="Revocar link"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>

            {/* URL del Link */}
            <div className="space-y-2">
              <label className="block text-xs font-medium text-gray-400 uppercase tracking-wider">
                URL del Magic Link
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={magicLink.magic_link || magicLink.url}
                  readOnly
                  className="flex-1 px-4 py-3 rounded-lg bg-black/30 border border-white/10 text-white text-sm font-mono focus:outline-none focus:border-purple-500 transition-all"
                />
                <button
                  onClick={() => copyToClipboard(magicLink.magic_link || magicLink.url)}
                  className="px-6 py-3 rounded-lg bg-white/10 hover:bg-white/20 text-white transition-all flex items-center gap-2"
                >
                  {copied ? (
                    <>
                      <Check className="w-5 h-5 text-green-400" />
                      <span className="hidden sm:inline">Copiado</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-5 h-5" />
                      <span className="hidden sm:inline">Copiar</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Token (opcional, para debug) */}
            <details className="text-xs text-gray-400">
              <summary className="cursor-pointer hover:text-gray-300">
                Información técnica
              </summary>
              <div className="mt-2 p-3 rounded bg-black/20 border border-white/5 font-mono">
                <div><strong>Token:</strong> {magicLink.access_token}</div>
                <div><strong>ID:</strong> {magicLink.link_id || magicLink.id}</div>
                <div><strong>Accesos:</strong> {magicLink.access_count || 0}</div>
              </div>
            </details>

            {/* Seguridad Info */}
            <div className="flex items-start gap-2 p-3 rounded-lg bg-blue-500/10 border border-blue-500/20">
              <Shield className="w-4 h-4 text-blue-400 flex-shrink-0 mt-0.5" />
              <p className="text-xs text-blue-300">
                Este link permite acceso directo a la entrevista sin necesidad de autenticación. 
                Compártelo solo con el candidato autorizado.
              </p>
            </div>

            {/* Botón para generar nuevo */}
            <button
              onClick={() => setMagicLink(null)}
              className="w-full px-4 py-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 text-sm transition-all"
            >
              Generar nuevo link
            </button>
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="p-4 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
          {error}
        </div>
      )}

      {/* Historial de Links */}
      {showHistory && existingLinks.length > 0 && (
        <div className="p-6 rounded-xl bg-white/5 backdrop-blur-lg border border-white/10">
          <h4 className="text-lg font-semibold text-white mb-4">Historial de Links</h4>
          <div className="space-y-3">
            {existingLinks.map((link) => {
              const isExpired = new Date(link.expires_at) < new Date();
              const isActive = link.is_active && !isExpired;

              return (
                <div
                  key={link.id}
                  className={`p-4 rounded-lg border ${
                    isActive
                      ? 'bg-green-500/5 border-green-500/20'
                      : 'bg-gray-500/5 border-gray-500/20 opacity-60'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <span className={`text-sm font-medium ${isActive ? 'text-green-400' : 'text-gray-400'}`}>
                          {isActive ? 'Activo' : isExpired ? 'Expirado' : 'Revocado'}
                        </span>
                        <span className="text-xs text-gray-500">•</span>
                        <span className="text-xs text-gray-400">
                          {formatExpiryDate(link.expires_at)}
                        </span>
                      </div>
                      <p className="text-xs text-gray-500 font-mono">
                        {link.access_token.substring(0, 16)}...
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        Accesos: {link.access_count || 0}
                      </p>
                    </div>

                    {isActive && (
                      <div className="flex gap-2">
                        <button
                          onClick={() => copyToClipboard(link.magic_link)}
                          className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-300 transition-all"
                          title="Copiar link"
                        >
                          <Copy className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => revokeLink(link.id)}
                          className="p-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 transition-all"
                          title="Revocar"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

export default MagicLinkGenerator;
