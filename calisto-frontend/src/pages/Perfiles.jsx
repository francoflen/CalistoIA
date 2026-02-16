import React, { useState, useEffect } from 'react';
import { Briefcase, Plus, Edit, Trash2, Search } from 'lucide-react';
import api from '../services/api';

const Perfiles = () => {
  const [perfiles, setPerfiles] = useState([]);
  const [busqueda, setBusqueda] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    cargarPerfiles();
  }, []);

  const cargarPerfiles = async () => {
    try {
      setIsLoading(true);
      const response = await api.get('/api/perfiles');
      
      if (response.data.success && response.data.data) {
        setPerfiles(response.data.data);
      } else {
        setPerfiles([]);
      }
    } catch (err) {
      console.error('Error cargando perfiles:', err);
      setPerfiles([]);
    } finally {
      setIsLoading(false);
    }
  };

  const perfilesFiltrados = perfiles.filter(perfil =>
    perfil.name?.toLowerCase().includes(busqueda.toLowerCase()) ||
    perfil.description?.toLowerCase().includes(busqueda.toLowerCase())
  );

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center">
            <Briefcase className="w-8 h-8 mr-3 text-primary" />
            Perfiles de Puesto
          </h1>
          <p className="text-gray-600 mt-2">
            Gestiona las competencias y requisitos por tipo de cargo
          </p>
        </div>
        <button 
          className="btn-primary flex items-center"
          onClick={() => alert('Función de crear perfil en desarrollo')}
        >
          <Plus className="w-5 h-5 mr-2" />
          Nuevo Perfil
        </button>
      </div>

      {/* Búsqueda */}
      <div className="card">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Buscar perfiles..."
            className="input-field pl-10"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
          />
        </div>
      </div>

      {/* Grid de Perfiles */}
      {perfilesFiltrados.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {perfilesFiltrados.map((perfil) => (
            <div key={perfil.id} className="card hover:shadow-xl transition-shadow">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-bold text-gray-900">{perfil.name}</h3>
                  <p className="text-sm text-gray-600 mt-1">{perfil.description || 'Sin descripción'}</p>
                  {perfil.department && (
                    <p className="text-xs text-gray-500 mt-1">Departamento: {perfil.department}</p>
                  )}
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  perfil.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {perfil.is_active ? 'Activo' : 'Inactivo'}
                </span>
              </div>

              <div className="bg-gray-50 rounded-lg p-3 mb-4">
                <p className="text-sm text-gray-600">
                  <span className="font-semibold text-gray-900">
                    {Object.keys(perfil.competencies_config || {}).length}
                  </span> competencias configuradas
                </p>
                {perfil.seniority_level && (
                  <p className="text-xs text-gray-500 mt-1">
                    Nivel: {perfil.seniority_level}
                  </p>
                )}
              </div>

              <div className="flex gap-2">
                <button 
                  className="flex-1 px-4 py-2 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors font-medium flex items-center justify-center"
                  onClick={() => alert('Función de edición en desarrollo')}
                >
                  <Edit className="w-4 h-4 mr-2" />
                  Editar
                </button>
                <button 
                  className="px-4 py-2 bg-red-50 text-red-700 rounded-lg hover:bg-red-100 transition-colors"
                  onClick={() => {
                    if (confirm('¿Eliminar este perfil?')) {
                      alert('Función de eliminación en desarrollo');
                    }
                  }}
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <Briefcase className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            {busqueda ? 'No se encontraron perfiles' : 'No hay perfiles disponibles'}
          </h3>
          <p className="text-gray-600 mb-6">
            {busqueda 
              ? 'Intenta con otros términos de búsqueda' 
              : 'Los perfiles de puesto están en desarrollo. Próximamente podrás crear y gestionar perfiles personalizados.'}
          </p>
          {!busqueda && (
            <button 
              className="btn-primary mx-auto flex items-center"
              onClick={() => alert('Función de crear perfil en desarrollo')}
            >
              <Plus className="w-5 h-5 mr-2" />
              Crear Primer Perfil
            </button>
          )}
        </div>
      )}

      {/* Información adicional */}
      {perfiles.length > 0 && (
        <div className="card bg-blue-50 border border-blue-200">
          <h3 className="font-semibold text-blue-900 mb-2">📝 Próximamente</h3>
          <ul className="space-y-1 text-sm text-blue-800">
            <li>• Crear y editar perfiles personalizados</li>
            <li>• Configurar competencias MONET por perfil</li>
            <li>• Establecer pesos y niveles mínimos</li>
            <li>• Asociar perfiles con entrevistas</li>
            <li>• Biblioteca de perfiles predefinidos</li>
          </ul>
        </div>
      )}
    </div>
  );
};

export default Perfiles;