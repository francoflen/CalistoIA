import React, { useState, useEffect } from 'react';
import { 
  Users, Plus, Search, Filter, Edit, Trash2, Eye, 
  Mail, Phone, Briefcase, Calendar, Tag, X, Check, ExternalLink
} from 'lucide-react';
import api from '../services/api';
import MagicLinkGenerator from '../components/MagicLinkGenerator';

const Candidatos = () => {
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [showModal, setShowModal] = useState(false);
  const [modalMode, setModalMode] = useState('create'); // 'create' | 'edit' | 'view'
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  
  // Magic Link states
  const [showMagicLinkModal, setShowMagicLinkModal] = useState(false);
  const [candidateInterviews, setCandidateInterviews] = useState([]);
  const [selectedInterview, setSelectedInterview] = useState(null);
  const [loadingInterviews, setLoadingInterviews] = useState(false);
  
  // Paginación
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const limit = 10;

  // Form data
  const [formData, setFormData] = useState({
    full_name: '',
    email: '',
    phone: '',
    current_position: '',
    current_company: '',
    years_of_experience: 0,
    experience_level: 'entry',
    education_level: '',
    university: '',
    degree: '',
    linkedin_url: '',
    portfolio_url: '',
    github_url: '',
    country: 'Chile',
    city: '',
    status: 'active',
    notes: '',
    tags: []
  });

  const [newTag, setNewTag] = useState('');

  useEffect(() => {
    loadCandidates();
  }, [page, statusFilter]);

  const loadCandidates = async () => {
    try {
      setLoading(true);
      const params = {
        page,
        limit,
        ...(statusFilter !== 'all' && { status: statusFilter }),
        ...(searchTerm && { search: searchTerm })
      };

      const response = await api.get('/candidates', { params });
      
      if (response.data.success) {
        setCandidates(response.data.data);
        setTotal(response.data.total);
        setTotalPages(Math.ceil(response.data.total / limit));
      }
    } catch (error) {
      console.error('Error cargando candidatos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    setPage(1);
    loadCandidates();
  };

  // ==================== MAGIC LINK FUNCTIONS ====================
  
  const loadCandidateInterviews = async (candidateId) => {
    try {
      setLoadingInterviews(true);
      const response = await api.get(`/candidates/${candidateId}/interviews`);
      
      if (response.data.success) {
        setCandidateInterviews(response.data.data);
        
        // Si solo hay una entrevista, seleccionarla automáticamente
        if (response.data.data.length === 1) {
          setSelectedInterview(response.data.data[0]);
        }
      }
    } catch (error) {
      console.error('Error cargando entrevistas del candidato:', error);
      setCandidateInterviews([]);
    } finally {
      setLoadingInterviews(false);
    }
  };

  const openMagicLinkModal = async (candidate) => {
    setSelectedCandidate(candidate);
    setShowMagicLinkModal(true);
    setSelectedInterview(null);
    await loadCandidateInterviews(candidate.id);
  };

  const closeMagicLinkModal = () => {
    setShowMagicLinkModal(false);
    setSelectedCandidate(null);
    setSelectedInterview(null);
    setCandidateInterviews([]);
  };

  // ==================== END MAGIC LINK FUNCTIONS ====================

  const openCreateModal = () => {
    setModalMode('create');
    setSelectedCandidate(null);
    setFormData({
      full_name: '',
      email: '',
      phone: '',
      current_position: '',
      current_company: '',
      years_of_experience: 0,
      experience_level: 'entry',
      education_level: '',
      university: '',
      degree: '',
      linkedin_url: '',
      portfolio_url: '',
      github_url: '',
      country: 'Chile',
      city: '',
      status: 'active',
      notes: '',
      tags: []
    });
    setShowModal(true);
  };

  const openEditModal = (candidate) => {
    setModalMode('edit');
    setSelectedCandidate(candidate);
    setFormData({
      full_name: candidate.full_name,
      email: candidate.email,
      phone: candidate.phone || '',
      current_position: candidate.current_position || '',
      current_company: candidate.current_company || '',
      years_of_experience: candidate.years_of_experience || 0,
      experience_level: candidate.experience_level || 'entry',
      education_level: candidate.education_level || '',
      university: candidate.university || '',
      degree: candidate.degree || '',
      linkedin_url: candidate.linkedin_url || '',
      portfolio_url: candidate.portfolio_url || '',
      github_url: candidate.github_url || '',
      country: candidate.country || 'Chile',
      city: candidate.city || '',
      status: candidate.status || 'active',
      notes: candidate.notes || '',
      tags: candidate.tags || []
    });
    setShowModal(true);
  };

  const openViewModal = (candidate) => {
    setModalMode('view');
    setSelectedCandidate(candidate);
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      if (modalMode === 'create') {
        await api.post('/candidates', formData);
      } else if (modalMode === 'edit') {
        await api.put(`/candidates/${selectedCandidate.id}`, formData);
      }
      
      setShowModal(false);
      loadCandidates();
    } catch (error) {
      console.error('Error guardando candidato:', error);
      alert(error.response?.data?.detail || 'Error al guardar candidato');
    }
  };

  const handleDelete = async (candidateId) => {
    if (!confirm('¿Estás seguro de eliminar este candidato?')) return;
    
    try {
      await api.delete(`/candidates/${candidateId}`);
      loadCandidates();
    } catch (error) {
      console.error('Error eliminando candidato:', error);
      alert(error.response?.data?.detail || 'Error al eliminar candidato');
    }
  };

  const addTag = () => {
    if (newTag && !formData.tags.includes(newTag)) {
      setFormData({ ...formData, tags: [...formData.tags, newTag] });
      setNewTag('');
    }
  };

  const removeTag = (tag) => {
    setFormData({ ...formData, tags: formData.tags.filter(t => t !== tag) });
  };

  const getStatusBadge = (status) => {
    const styles = {
      active: 'bg-green-100 text-green-800',
      inactive: 'bg-gray-100 text-gray-800',
      hired: 'bg-blue-100 text-blue-800',
      rejected: 'bg-red-100 text-red-800',
      in_process: 'bg-yellow-100 text-yellow-800'
    };
    
    const labels = {
      active: 'Activo',
      inactive: 'Inactivo',
      hired: 'Contratado',
      rejected: 'Rechazado',
      in_process: 'En Proceso'
    };
    
    return (
      <span className={`px-3 py-1 rounded-full text-xs font-medium ${styles[status]}`}>
        {labels[status]}
      </span>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Candidatos</h1>
          <p className="text-gray-600 mt-1">Gestiona tu base de datos de candidatos</p>
        </div>
        <button onClick={openCreateModal} className="btn-primary flex items-center">
          <Plus className="w-5 h-5 mr-2" />
          Nuevo Candidato
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Search */}
          <div className="md:col-span-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Buscar por nombre o email..."
                className="input-field pl-10"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>
          </div>

          {/* Status Filter */}
          <div>
            <select
              className="input-field"
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setPage(1);
              }}
            >
              <option value="all">Todos los estados</option>
              <option value="active">Activos</option>
              <option value="in_process">En Proceso</option>
              <option value="hired">Contratados</option>
              <option value="rejected">Rechazados</option>
              <option value="inactive">Inactivos</option>
            </select>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Total</p>
              <p className="text-2xl font-bold text-blue-600">{total}</p>
            </div>
            <Users className="w-8 h-8 text-blue-600" />
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="card">
        {loading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
          </div>
        ) : candidates.length === 0 ? (
          <div className="text-center py-12">
            <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No hay candidatos</h3>
            <p className="text-gray-600 mb-4">Comienza agregando tu primer candidato</p>
            <button onClick={openCreateModal} className="btn-primary">
              <Plus className="w-5 h-5 mr-2 inline" />
              Crear Candidato
            </button>
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-3 px-4 font-semibold text-gray-700">Nombre</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-700">Contacto</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-700">Posición</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-700">Experiencia</th>
                    <th className="text-left py-3 px-4 font-semibold text-gray-700">Estado</th>
                    <th className="text-right py-3 px-4 font-semibold text-gray-700">Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {candidates.map((candidate) => (
                    <tr key={candidate.id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-4 px-4">
                        <div>
                          <p className="font-medium text-gray-900">{candidate.full_name}</p>
                          {candidate.tags && candidate.tags.length > 0 && (
                            <div className="flex gap-1 mt-1">
                              {candidate.tags.slice(0, 2).map((tag, idx) => (
                                <span key={idx} className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
                                  {tag}
                                </span>
                              ))}
                              {candidate.tags.length > 2 && (
                                <span className="text-xs text-gray-500">+{candidate.tags.length - 2}</span>
                              )}
                            </div>
                          )}
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <div className="text-sm">
                          <p className="flex items-center text-gray-600">
                            <Mail className="w-4 h-4 mr-1" />
                            {candidate.email}
                          </p>
                          {candidate.phone && (
                            <p className="flex items-center text-gray-600 mt-1">
                              <Phone className="w-4 h-4 mr-1" />
                              {candidate.phone}
                            </p>
                          )}
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <div className="text-sm">
                          <p className="font-medium text-gray-900">{candidate.current_position || '-'}</p>
                          <p className="text-gray-600">{candidate.current_company || '-'}</p>
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <span className="text-sm text-gray-600">
                          {candidate.years_of_experience} años
                        </span>
                      </td>
                      <td className="py-4 px-4">
                        {getStatusBadge(candidate.status)}
                      </td>
                      <td className="py-4 px-4">
                        <div className="flex justify-end gap-2">
                          <button
                            onClick={() => openMagicLinkModal(candidate)}
                            className="p-2 text-purple-600 hover:bg-purple-50 rounded-lg transition"
                            title="Generar Magic Link"
                          >
                            <ExternalLink className="w-4 h-4" />
                          </button>
                          
                          <button
                            onClick={() => openViewModal(candidate)}
                            className="p-2 text-gray-600 hover:bg-gray-100 rounded-lg transition"
                            title="Ver detalles"
                          >
                            <Eye className="w-4 h-4" />
                          </button>
                          <button
                            onClick={() => openEditModal(candidate)}
                            className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition"
                            title="Editar"
                          >
                            <Edit className="w-4 h-4" />
                          </button>
                          <button
                            onClick={() => handleDelete(candidate.id)}
                            className="p-2 text-red-600 hover:bg-red-50 rounded-lg transition"
                            title="Eliminar"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-6 pt-4 border-t">
                <p className="text-sm text-gray-600">
                  Mostrando {(page - 1) * limit + 1} - {Math.min(page * limit, total)} de {total} candidatos
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={() => setPage(p => Math.max(1, p - 1))}
                    disabled={page === 1}
                    className="px-4 py-2 border rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                  >
                    Anterior
                  </button>
                  <span className="px-4 py-2 border rounded-lg bg-primary text-white">
                    {page}
                  </span>
                  <button
                    onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                    disabled={page === totalPages}
                    className="px-4 py-2 border rounded-lg disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-50"
                  >
                    Siguiente
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* ==================== MODAL DE MAGIC LINK ==================== */}
      {showMagicLinkModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-gray-900 rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl">
            {/* Header */}
            <div className="sticky top-0 bg-gray-900 border-b border-gray-700 px-6 py-4 flex items-center justify-between rounded-t-2xl">
              <div>
                <h2 className="text-2xl font-bold text-white">Magic Link</h2>
                <p className="text-sm text-gray-400 mt-1">
                  {selectedCandidate?.full_name}
                </p>
              </div>
              <button
                onClick={closeMagicLinkModal}
                className="text-gray-400 hover:text-gray-200 transition"
              >
                <X className="w-6 h-6" />
              </button>
            </div>

            {/* Body */}
            <div className="p-6 space-y-6">
              {/* Selector de Entrevista */}
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Selecciona la Entrevista
                </label>
                
                {loadingInterviews ? (
                  <div className="flex items-center justify-center py-8">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-600"></div>
                    <span className="ml-3 text-gray-300">Cargando entrevistas...</span>
                  </div>
                ) : candidateInterviews.length === 0 ? (
                  <div className="text-center py-8 px-4 bg-yellow-500/10 rounded-lg border border-yellow-500/30">
                    <Briefcase className="w-12 h-12 text-yellow-500 mx-auto mb-3" />
                    <p className="text-yellow-300 font-medium mb-2">
                      Este candidato no tiene entrevistas
                    </p>
                    <p className="text-sm text-yellow-400">
                      Crea una entrevista primero para generar un magic link
                    </p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {candidateInterviews.map((interview) => (
                      <div
                        key={interview.id}
                        onClick={() => setSelectedInterview(interview)}
                        className={`p-4 rounded-lg border-2 cursor-pointer transition ${
                          selectedInterview?.id === interview.id
                            ? 'border-purple-500 bg-purple-500/10 backdrop-blur-sm'
                            : 'border-gray-700 hover:border-purple-400 bg-gray-800/50 backdrop-blur-sm'
                        }`}
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <h3 className="font-semibold text-white">
                              {interview.title}
                            </h3>
                            <p className="text-sm text-gray-300 mt-1">
                              {interview.position_applied || 'Sin posición'}
                            </p>
                            <div className="flex items-center gap-4 mt-2 text-xs text-gray-400">
                              <span className="flex items-center">
                                <Calendar className="w-3 h-3 mr-1" />
                                {new Date(interview.created_at).toLocaleDateString('es-CL')}
                              </span>
                              <span className={`px-2 py-1 rounded-full font-medium ${
                                interview.status === 'completed' ? 'bg-green-500/20 text-green-300 border border-green-500/30' :
                                interview.status === 'in_progress' ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30' :
                                'bg-gray-500/20 text-gray-300 border border-gray-500/30'
                              }`}>
                                {interview.status === 'completed' ? 'Completada' :
                                 interview.status === 'in_progress' ? 'En Progreso' :
                                 'Creada'}
                              </span>
                            </div>
                          </div>
                          {selectedInterview?.id === interview.id && (
                            <Check className="w-6 h-6 text-purple-400 flex-shrink-0" />
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Generador de Magic Link */}
              {selectedInterview && (
                <div className="pt-4 border-t border-gray-700">
                  <MagicLinkGenerator 
                    interviewId={selectedInterview.id}
                    onLinkCreated={(link) => {
                      console.log('[OK] Magic link creado:', link);
                    }}
                  />
                </div>
              )}
            </div>

            {/* Footer */}
            <div className="sticky bottom-0 bg-gray-800/50 backdrop-blur-sm px-6 py-4 border-t border-gray-700 rounded-b-2xl">
              <button
                onClick={closeMagicLinkModal}
                className="w-full px-6 py-3 rounded-lg bg-gray-700 hover:bg-gray-600 text-white font-medium transition border border-gray-600"
              >
                Cerrar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ==================== MODAL DE CREAR/EDITAR CANDIDATO ==================== */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
            <div className="sticky top-0 bg-white border-b px-6 py-4 flex items-center justify-between">
              <h2 className="text-2xl font-bold text-gray-900">
                {modalMode === 'create' && 'Nuevo Candidato'}
                {modalMode === 'edit' && 'Editar Candidato'}
                {modalMode === 'view' && 'Detalles del Candidato'}
              </h2>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600">
                <X className="w-6 h-6" />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="p-6">
              {modalMode === 'view' ? (
                <div className="space-y-6">
                  <p className="text-center text-gray-600">Vista de detalles en desarrollo</p>
                </div>
              ) : (
                <div className="space-y-6">
                  {/* Información Personal */}
                  <div>
                    <h3 className="text-lg font-semibold mb-4">Información Personal</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Nombre Completo *
                        </label>
                        <input
                          type="text"
                          required
                          className="input-field"
                          value={formData.full_name}
                          onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Email *
                        </label>
                        <input
                          type="email"
                          required
                          className="input-field"
                          value={formData.email}
                          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Teléfono
                        </label>
                        <input
                          type="tel"
                          className="input-field"
                          value={formData.phone}
                          onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Estado
                        </label>
                        <select
                          className="input-field"
                          value={formData.status}
                          onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                        >
                          <option value="active">Activo</option>
                          <option value="in_process">En Proceso</option>
                          <option value="hired">Contratado</option>
                          <option value="rejected">Rechazado</option>
                          <option value="inactive">Inactivo</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Información Profesional */}
                  <div>
                    <h3 className="text-lg font-semibold mb-4">Información Profesional</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Posición Actual
                        </label>
                        <input
                          type="text"
                          className="input-field"
                          value={formData.current_position}
                          onChange={(e) => setFormData({ ...formData, current_position: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Empresa Actual
                        </label>
                        <input
                          type="text"
                          className="input-field"
                          value={formData.current_company}
                          onChange={(e) => setFormData({ ...formData, current_company: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Años de Experiencia
                        </label>
                        <input
                          type="number"
                          min="0"
                          className="input-field"
                          value={formData.years_of_experience}
                          onChange={(e) => setFormData({ ...formData, years_of_experience: parseInt(e.target.value) || 0 })}
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                          Nivel de Experiencia
                        </label>
                        <select
                          className="input-field"
                          value={formData.experience_level}
                          onChange={(e) => setFormData({ ...formData, experience_level: e.target.value })}
                        >
                          <option value="entry">Entry</option>
                          <option value="junior">Junior</option>
                          <option value="mid">Mid</option>
                          <option value="senior">Senior</option>
                          <option value="expert">Expert</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Tags */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Tags
                    </label>
                    <div className="flex gap-2 mb-2">
                      <input
                        type="text"
                        className="input-field flex-1"
                        placeholder="Agregar tag..."
                        value={newTag}
                        onChange={(e) => setNewTag(e.target.value)}
                        onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
                      />
                      <button
                        type="button"
                        onClick={addTag}
                        className="btn-secondary"
                      >
                        Agregar
                      </button>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {formData.tags.map((tag, idx) => (
                        <span key={idx} className="inline-flex items-center bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm">
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeTag(tag)}
                            className="ml-2 hover:text-blue-600"
                          >
                            <X className="w-3 h-3" />
                          </button>
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Notas */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Notas
                    </label>
                    <textarea
                      rows="3"
                      className="input-field"
                      value={formData.notes}
                      onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                      placeholder="Notas adicionales sobre el candidato..."
                    />
                  </div>

                  {/* Buttons */}
                  <div className="flex justify-end gap-3 pt-4 border-t">
                    <button
                      type="button"
                      onClick={() => setShowModal(false)}
                      className="btn-secondary"
                    >
                      Cancelar
                    </button>
                    <button type="submit" className="btn-primary">
                      {modalMode === 'create' ? 'Crear Candidato' : 'Guardar Cambios'}
                    </button>
                  </div>
                </div>
              )}
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Candidatos;