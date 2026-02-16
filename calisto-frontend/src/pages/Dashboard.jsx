import React, { useState, useEffect, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  Users, 
  TrendingUp, 
  Clock, 
  CheckCircle, 
  UserPlus, 
  ArrowRight, 
  Search, 
  Filter, 
  ChevronDown,
  ChevronUp,
  RefreshCw,
  BarChart2,
  PieChart,
  Calendar,
  Target,
  Play,
  FileText,
  AlertCircle,
  X,
  Activity
} from 'lucide-react';
import api from '../services/api';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';
import { Doughnut, Bar, Line } from 'react-chartjs-2';

// Registrar componentes de Chart.js
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

// Componente de carga
const SkeletonLoader = () => (
  <div className="space-y-6 animate-pulse p-6">
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {[1, 2, 3, 4].map((i) => (
        <div key={i} className="bg-slate-800 rounded-2xl p-6 h-32"></div>
      ))}
    </div>
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div className="bg-slate-800 rounded-2xl p-6 h-80"></div>
      <div className="bg-slate-800 rounded-2xl p-6 h-80"></div>
    </div>
    <div className="bg-slate-800 rounded-2xl p-6 h-48"></div>
    <div className="bg-slate-800 rounded-2xl p-6 h-96"></div>
  </div>
);

const Dashboard = () => {
  const navigate = useNavigate();
  
  // Estados principales
  const [stats, setStats] = useState({
    totalEntrevistas: 0,
    entrevistasCreadas: 0,
    entrevistasActivas: 0,
    entrevistasCompletadas: 0,
    candidatosEvaluados: 0,
    promedioScore: 0
  });
  
  const [interviews, setInterviews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState('');
  
  // Estados de filtros
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [scoreMin, setScoreMin] = useState('');
  const [scoreMax, setScoreMax] = useState('');
  const [sortConfig, setSortConfig] = useState({ key: 'fecha', direction: 'desc' });

  // Cargar datos iniciales
  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async (showLoading = true) => {
    try {
      if (showLoading) setIsLoading(true);
      else setIsRefreshing(true);
      setError('');
      
      console.log('Cargando datos del dashboard...');
      
      // Cargar estadÃ­sticas y entrevistas en paralelo
      const [statsRes, interviewsRes] = await Promise.all([
        api.get('/api/entrevistas/stats'),
        api.get('/api/entrevistas/recientes', {
          params: { limit: 100, includeScores: true }
        })
      ]);

      console.log('Stats response:', statsRes.data);
      console.log('Interviews response:', interviewsRes.data);

      // Procesar estadÃ­sticas
      if (statsRes.data?.success) {
        const data = statsRes.data.data;
        setStats({
          totalEntrevistas: data.totalEntrevistas || 0,
          entrevistasCreadas: (data.totalEntrevistas || 0) - (data.entrevistasActivas || 0) - (data.entrevistasCompletadas || 0),
          entrevistasActivas: data.entrevistasActivas || 0,
          entrevistasCompletadas: data.entrevistasCompletadas || 0,
          candidatosEvaluados: data.candidatosEvaluados || 0,
          promedioScore: data.promedioScore || 0
        });
      }

      // Procesar entrevistas - CORREGIDO: usar campos que devuelve el backend
      if (interviewsRes.data?.success) {
        const rawInterviews = interviewsRes.data.data || [];
        
        console.log('Raw interviews del backend:', rawInterviews);
        
        // El backend YA devuelve los campos mapeados: candidato, puesto, etc.
        const formatted = rawInterviews.map(interview => ({
          id: interview.id,
          // El backend devuelve 'candidato' directamente
          candidato: interview.candidato || 'Sin nombre',
          empresa: interview.empresa || 'Sin empresa',
          puesto: interview.puesto || 'Sin especificar',
          fecha: interview.fecha || new Date().toISOString(),
          score: interview.score,
          estado: interview.estado || 'created',
          tipo: interview.tipo || 'mixed',
          tieneEvaluacion: interview.tieneEvaluacion || false
        }));
        
        console.log('Entrevistas formateadas:', formatted);
        setInterviews(formatted);
      }

    } catch (err) {
      console.error('Error cargando dashboard:', err);
      setError('Error al cargar los datos. Verifica la conexiÃ³n con el servidor.');
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  // ==================== DATOS PARA GRÃFICOS ====================
  
  // DistribuciÃ³n por estado (grÃ¡fico de dona)
  const statusChartData = useMemo(() => {
    const created = interviews.filter(i => i.estado === 'created').length;
    const inProgress = interviews.filter(i => i.estado === 'in_progress').length;
    const completed = interviews.filter(i => i.estado === 'completed').length;
    
    return {
      labels: ['Creadas', 'En Progreso', 'Completadas'],
      datasets: [{
        data: [created, inProgress, completed],
        backgroundColor: [
          'rgba(148, 163, 184, 0.8)', // slate
          'rgba(251, 191, 36, 0.8)',  // amber
          'rgba(34, 197, 94, 0.8)',   // green
        ],
        borderColor: [
          'rgba(148, 163, 184, 1)',
          'rgba(251, 191, 36, 1)',
          'rgba(34, 197, 94, 1)',
        ],
        borderWidth: 2,
        hoverOffset: 4
      }]
    };
  }, [interviews]);

  // Tabla de rendimiento por mes
  const performanceData = useMemo(() => {
    if (!interviews || interviews.length === 0) return [];

    const grouped = {};
    
    interviews.forEach(interview => {
      const date = new Date(interview.fecha);
      const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
      const label = date.toLocaleDateString('es-CL', { month: 'short', year: '2-digit' });
      
      if (!grouped[key]) {
        grouped[key] = {
          key,
          label,
          total: 0,
          completed: 0,
          inProgress: 0,
          created: 0,
          scores: []
        };
      }
      
      grouped[key].total++;
      
      if (interview.estado === 'completed') {
        grouped[key].completed++;
        if (interview.score !== null && interview.score !== undefined) {
          grouped[key].scores.push(interview.score);
        }
      } else if (interview.estado === 'in_progress') {
        grouped[key].inProgress++;
      } else {
        grouped[key].created++;
      }
    });

    return Object.values(grouped)
      .sort((a, b) => a.key.localeCompare(b.key))
      .map(item => ({
        ...item,
        avgScore: item.scores.length > 0 
          ? Math.round(item.scores.reduce((a, b) => a + b, 0) / item.scores.length)
          : 0,
        tasaCompletado: item.total > 0 ? Math.round((item.completed / item.total) * 100) : 0,
        estado: item.scores.length === 0 ? 'Sin evaluar' :
                item.scores.reduce((a, b) => a + b, 0) / item.scores.length >= 80 ? 'Excelente' :
                item.scores.reduce((a, b) => a + b, 0) / item.scores.length >= 60 ? 'Bueno' : 'Necesita Mejora'
      }));
  }, [interviews]);

  // Datos para grÃ¡fico de barras (entrevistas por mes)
  const barChartData = useMemo(() => {
    return {
      labels: performanceData.map(p => p.label),
      datasets: [
        {
          label: 'Completadas',
          data: performanceData.map(p => p.completed),
          backgroundColor: 'rgba(34, 197, 94, 0.8)',
          borderColor: 'rgba(34, 197, 94, 1)',
          borderWidth: 1,
          borderRadius: 4,
        },
        {
          label: 'En Progreso',
          data: performanceData.map(p => p.inProgress),
          backgroundColor: 'rgba(251, 191, 36, 0.8)',
          borderColor: 'rgba(251, 191, 36, 1)',
          borderWidth: 1,
          borderRadius: 4,
        },
        {
          label: 'Creadas',
          data: performanceData.map(p => p.created),
          backgroundColor: 'rgba(148, 163, 184, 0.8)',
          borderColor: 'rgba(148, 163, 184, 1)',
          borderWidth: 1,
          borderRadius: 4,
        }
      ]
    };
  }, [performanceData]);

  // Datos para grÃ¡fico de lÃ­nea (tendencia de scores)
  const lineChartData = useMemo(() => {
    const dataWithScores = performanceData.filter(p => p.avgScore > 0);
    
    return {
      labels: dataWithScores.map(p => p.label),
      datasets: [{
        label: 'Score Promedio',
        data: dataWithScores.map(p => p.avgScore),
        borderColor: 'rgba(99, 102, 241, 1)',
        backgroundColor: 'rgba(99, 102, 241, 0.1)',
        fill: true,
        tension: 0.4,
        pointBackgroundColor: 'rgba(99, 102, 241, 1)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 6,
      }]
    };
  }, [performanceData]);

  // ==================== FILTRADO ====================

  const filteredInterviews = useMemo(() => {
    let result = [...interviews];
    
    if (searchTerm) {
      const term = searchTerm.toLowerCase();
      result = result.filter(i => 
        (i.candidato && i.candidato.toLowerCase().includes(term)) ||
        (i.puesto && i.puesto.toLowerCase().includes(term)) ||
        (i.empresa && i.empresa.toLowerCase().includes(term))
      );
    }
    
    if (statusFilter !== 'all') {
      result = result.filter(i => i.estado === statusFilter);
    }
    
    if (dateFrom) {
      result = result.filter(i => new Date(i.fecha) >= new Date(dateFrom));
    }
    
    if (dateTo) {
      result = result.filter(i => new Date(i.fecha) <= new Date(dateTo + 'T23:59:59'));
    }
    
    if (scoreMin !== '') {
      result = result.filter(i => i.score !== null && i.score >= parseInt(scoreMin));
    }
    
    if (scoreMax !== '') {
      result = result.filter(i => i.score !== null && i.score <= parseInt(scoreMax));
    }
    
    if (sortConfig.key) {
      result.sort((a, b) => {
        let aVal = a[sortConfig.key];
        let bVal = b[sortConfig.key];
        
        if (aVal === null || aVal === undefined) aVal = sortConfig.direction === 'asc' ? Infinity : -Infinity;
        if (bVal === null || bVal === undefined) bVal = sortConfig.direction === 'asc' ? Infinity : -Infinity;
        
        if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1;
        if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1;
        return 0;
      });
    }
    
    return result;
  }, [interviews, searchTerm, statusFilter, dateFrom, dateTo, scoreMin, scoreMax, sortConfig]);

  const handleSort = (key) => {
    setSortConfig(prev => ({
      key,
      direction: prev.key === key && prev.direction === 'desc' ? 'asc' : 'desc'
    }));
  };

  const clearFilters = () => {
    setSearchTerm('');
    setStatusFilter('all');
    setDateFrom('');
    setDateTo('');
    setScoreMin('');
    setScoreMax('');
  };

  const activeFiltersCount = [
    statusFilter !== 'all',
    searchTerm,
    dateFrom,
    dateTo,
    scoreMin,
    scoreMax
  ].filter(Boolean).length;

  // ==================== HELPERS ====================

  const getStatusBadge = (status) => {
    const badges = {
      created: { bg: 'bg-gray-500/20', text: 'text-gray-300', label: 'Creada' },
      in_progress: { bg: 'bg-yellow-500/20', text: 'text-yellow-300', label: 'En Progreso' },
      completed: { bg: 'bg-green-500/20', text: 'text-green-300', label: 'Completada' }
    };
    const badge = badges[status] || badges.created;
    return (
      <span className={`px-3 py-1 rounded-full text-xs font-medium ${badge.bg} ${badge.text}`}>
        {badge.label}
      </span>
    );
  };

  const getScoreDisplay = (score) => {
    if (score === null || score === undefined) {
      return <span className="text-gray-500">Pendiente</span>;
    }
    const color = score >= 80 ? 'text-green-400' : score >= 60 ? 'text-yellow-400' : 'text-red-400';
    return <span className={`font-bold ${color}`}>{score.toFixed(1)}%</span>;
  };

  const StatCard = ({ icon: Icon, title, value, subtitle, gradient }) => (
    <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6 hover:border-slate-600 transition-all">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-400 mb-1">{title}</p>
          <p className={`text-3xl font-bold bg-gradient-to-r ${gradient} bg-clip-text text-transparent`}>
            {value}
          </p>
          {subtitle && <p className="text-xs text-gray-500 mt-1">{subtitle}</p>}
        </div>
        <div className={`p-3 rounded-xl bg-gradient-to-br ${gradient}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
    </div>
  );

  // Opciones para grÃ¡ficos
  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          color: '#94a3b8',
          padding: 20,
          font: { size: 12 }
        }
      }
    }
  };

  const barOptions = {
    ...chartOptions,
    scales: {
      x: {
        stacked: true,
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
        ticks: { color: '#94a3b8' }
      },
      y: {
        stacked: true,
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
        ticks: { color: '#94a3b8' }
      }
    }
  };

  const lineOptions = {
    ...chartOptions,
    scales: {
      x: {
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
        ticks: { color: '#94a3b8' }
      },
      y: {
        min: 0,
        max: 100,
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
        ticks: { 
          color: '#94a3b8',
          callback: (value) => `${value}%`
        }
      }
    }
  };

  if (isLoading) {
    return <SkeletonLoader />;
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Dashboard</h1>
          <p className="text-gray-400 mt-1">Resumen de actividad del sistema</p>
        </div>
        <Link 
          to="/entrevista/nueva" 
          className="inline-flex items-center px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-medium rounded-xl hover:from-blue-600 hover:to-purple-700 transition-all shadow-lg"
        >
          <UserPlus className="w-5 h-5 mr-2" />
          Nueva Entrevista
        </Link>
      </div>

      {error && (
        <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-400" />
          <span className="text-red-300">{error}</span>
          <button onClick={() => setError('')} className="ml-auto text-red-400 hover:text-red-300">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon={Users}
          title="Total Entrevistas"
          value={stats.totalEntrevistas}
          subtitle={`${stats.entrevistasCompletadas} completadas`}
          gradient="from-blue-500 to-cyan-500"
        />
        <StatCard
          icon={Play}
          title="En Progreso"
          value={stats.entrevistasActivas}
          subtitle={`${stats.entrevistasCreadas} por iniciar`}
          gradient="from-yellow-500 to-orange-500"
        />
        <StatCard
          icon={CheckCircle}
          title="Completadas"
          value={stats.entrevistasCompletadas}
          subtitle={`${stats.candidatosEvaluados} evaluados`}
          gradient="from-green-500 to-emerald-500"
        />
        <StatCard
          icon={Target}
          title="Score Promedio"
          value={stats.promedioScore > 0 ? `${stats.promedioScore}%` : '-'}
          subtitle={stats.promedioScore >= 80 ? 'Excelente' : stats.promedioScore >= 60 ? 'Bueno' : 'Por mejorar'}
          gradient="from-purple-500 to-pink-500"
        />
      </div>

      {/* ============ GRÃFICOS DE ANÃLISIS ============ */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* GrÃ¡fico de Dona - DistribuciÃ³n por Estado */}
        <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <PieChart className="w-5 h-5 text-purple-400" />
            DistribuciÃ³n por Estado
          </h2>
          <div className="h-64">
            {interviews.length > 0 ? (
              <Doughnut data={statusChartData} options={chartOptions} />
            ) : (
              <div className="h-full flex items-center justify-center text-gray-500">
                No hay datos disponibles
              </div>
            )}
          </div>
        </div>

        {/* GrÃ¡fico de Barras - Entrevistas por PerÃ­odo */}
        <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <BarChart2 className="w-5 h-5 text-blue-400" />
            Entrevistas por PerÃ­odo
          </h2>
          <div className="h-64">
            {performanceData.length > 0 ? (
              <Bar data={barChartData} options={barOptions} />
            ) : (
              <div className="h-full flex items-center justify-center text-gray-500">
                No hay datos disponibles
              </div>
            )}
          </div>
        </div>
      </div>

      {/* GrÃ¡fico de LÃ­nea - Tendencia de Scores */}
      {lineChartData.labels.length > 0 && (
        <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-indigo-400" />
            Tendencia de Scores
          </h2>
          <div className="h-64">
            <Line data={lineChartData} options={lineOptions} />
          </div>
        </div>
      )}

      {/* ============ TABLA DE RESUMEN DE RENDIMIENTO ============ */}
      <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <TrendingUp className="w-5 h-5 text-green-400" />
          Resumen de Rendimiento por PerÃ­odo
        </h2>
        
        {performanceData.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            <Calendar className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p>No hay datos de rendimiento disponibles</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">PerÃ­odo</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">Total</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">Completadas</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">Tasa Completado</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">Score Promedio</th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400 uppercase tracking-wider">Estado</th>
                </tr>
              </thead>
              <tbody>
                {performanceData.map((item, index) => (
                  <tr 
                    key={item.key} 
                    className={`border-b border-slate-700/50 hover:bg-slate-700/30 transition-colors ${
                      index % 2 === 0 ? 'bg-slate-800/30' : ''
                    }`}
                  >
                    <td className="py-4 px-4 text-white font-medium">{item.label}</td>
                    <td className="py-4 px-4 text-center text-gray-300">{item.total}</td>
                    <td className="py-4 px-4 text-center text-green-400 font-medium">{item.completed}</td>
                    <td className="py-4 px-4">
                      <div className="flex items-center justify-center gap-2">
                        <div className="w-20 bg-slate-700 rounded-full h-2">
                          <div 
                            className="h-2 rounded-full bg-blue-500 transition-all"
                            style={{ width: `${item.tasaCompletado}%` }}
                          />
                        </div>
                        <span className="text-gray-300 text-sm w-10">{item.tasaCompletado}%</span>
                      </div>
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center justify-center gap-2">
                        <div className="w-24 bg-slate-700 rounded-full h-2.5">
                          <div 
                            className={`h-2.5 rounded-full transition-all ${
                              item.avgScore >= 80 ? 'bg-green-500' : 
                              item.avgScore >= 60 ? 'bg-yellow-500' : 
                              item.avgScore > 0 ? 'bg-red-500' : 'bg-gray-600'
                            }`}
                            style={{ width: `${Math.min(100, item.avgScore)}%` }}
                          />
                        </div>
                        <span className="text-gray-300 w-12 text-right">{item.avgScore}%</span>
                      </div>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        item.estado === 'Excelente' ? 'bg-green-500/20 text-green-300' :
                        item.estado === 'Bueno' ? 'bg-blue-500/20 text-blue-300' :
                        item.estado === 'Necesita Mejora' ? 'bg-red-500/20 text-red-300' :
                        'bg-gray-500/20 text-gray-400'
                      }`}>
                        {item.estado}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* ============ ENTREVISTAS RECIENTES CON FILTROS ============ */}
      <div className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-2xl p-6">
        {/* Header con filtros */}
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 mb-6">
          <div>
            <h2 className="text-xl font-bold text-white">Entrevistas Recientes</h2>
            <p className="text-sm text-gray-400 mt-1">
              Mostrando {filteredInterviews.length} de {interviews.length} entrevistas
            </p>
          </div>
          
          <div className="flex flex-wrap gap-3">
            {/* BÃºsqueda */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Buscar por nombre o puesto..."
                className="pl-10 pr-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:border-blue-500 w-64"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>

            {/* Filtro de estado */}
            <select
              className="px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:border-blue-500 cursor-pointer"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="all">Todos los estados</option>
              <option value="created">Creadas</option>
              <option value="in_progress">En progreso</option>
              <option value="completed">Completadas</option>
            </select>

            {/* Toggle filtros avanzados */}
            <button
              onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
              className={`px-4 py-2 border rounded-lg flex items-center gap-2 transition-colors ${
                showAdvancedFilters || activeFiltersCount > 0
                  ? 'bg-blue-500/20 border-blue-500 text-blue-300'
                  : 'bg-slate-700 border-slate-600 text-gray-300 hover:border-slate-500'
              }`}
            >
              <Filter className="w-4 h-4" />
              Filtros
              {activeFiltersCount > 0 && (
                <span className="bg-blue-500 text-white text-xs px-2 py-0.5 rounded-full">
                  {activeFiltersCount}
                </span>
              )}
            </button>

            {/* BotÃ³n actualizar */}
            <button
              onClick={() => loadDashboardData(false)}
              disabled={isRefreshing}
              className="px-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-gray-300 hover:bg-slate-600 flex items-center gap-2 disabled:opacity-50"
            >
              <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
              Actualizar
            </button>

            {/* Ver todas */}
            <Link
              to="/candidatos"
              className="px-4 py-2 bg-blue-500 hover:bg-blue-600 rounded-lg text-white flex items-center gap-2"
            >
              Ver todas
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>

        {/* Filtros avanzados */}
        {showAdvancedFilters && (
          <div className="bg-slate-700/50 rounded-xl p-4 mb-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-medium text-gray-300">Filtros Avanzados</h3>
              {activeFiltersCount > 0 && (
                <button
                  onClick={clearFilters}
                  className="text-sm text-red-400 hover:text-red-300 flex items-center gap-1"
                >
                  <X className="w-3 h-3" />
                  Limpiar filtros
                </button>
              )}
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Fecha desde</label>
                <input
                  type="date"
                  className="w-full px-3 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                />
              </div>
              
              <div>
                <label className="block text-xs text-gray-400 mb-1">Fecha hasta</label>
                <input
                  type="date"
                  className="w-full px-3 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white focus:outline-none focus:border-blue-500"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                />
              </div>
              
              <div>
                <label className="block text-xs text-gray-400 mb-1">Score mÃ­nimo</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  placeholder="0"
                  className="w-full px-3 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
                  value={scoreMin}
                  onChange={(e) => setScoreMin(e.target.value)}
                />
              </div>
              
              <div>
                <label className="block text-xs text-gray-400 mb-1">Score mÃ¡ximo</label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  placeholder="100"
                  className="w-full px-3 py-2 bg-slate-600 border border-slate-500 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
                  value={scoreMax}
                  onChange={(e) => setScoreMax(e.target.value)}
                />
              </div>
            </div>
          </div>
        )}

        {/* Tabla de entrevistas */}
        {filteredInterviews.length === 0 ? (
          <div className="text-center py-12">
            <Clock className="w-16 h-16 text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-white mb-2">No hay entrevistas</h3>
            <p className="text-gray-400 mb-6">
              {activeFiltersCount > 0 
                ? 'No se encontraron entrevistas con los filtros aplicados'
                : 'Comienza creando tu primera entrevista'}
            </p>
            {activeFiltersCount > 0 ? (
              <button onClick={clearFilters} className="text-blue-400 hover:text-blue-300 underline">
                Limpiar filtros
              </button>
            ) : (
              <Link to="/entrevista/nueva" className="inline-flex items-center px-6 py-3 bg-blue-500 hover:bg-blue-600 text-white rounded-lg">
                <UserPlus className="w-5 h-5 mr-2" />
                Crear Entrevista
              </Link>
            )}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th 
                    className="text-left py-3 px-4 text-sm font-medium text-gray-400 cursor-pointer hover:text-white"
                    onClick={() => handleSort('candidato')}
                  >
                    <div className="flex items-center gap-1">
                      Candidato
                      {sortConfig.key === 'candidato' && (
                        sortConfig.direction === 'asc' ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />
                      )}
                    </div>
                  </th>
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-400">Puesto</th>
                  <th 
                    className="text-left py-3 px-4 text-sm font-medium text-gray-400 cursor-pointer hover:text-white"
                    onClick={() => handleSort('fecha')}
                  >
                    <div className="flex items-center gap-1">
                      Fecha
                      {sortConfig.key === 'fecha' && (
                        sortConfig.direction === 'asc' ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />
                      )}
                    </div>
                  </th>
                  <th 
                    className="text-center py-3 px-4 text-sm font-medium text-gray-400 cursor-pointer hover:text-white"
                    onClick={() => handleSort('score')}
                  >
                    <div className="flex items-center justify-center gap-1">
                      Score
                      {sortConfig.key === 'score' && (
                        sortConfig.direction === 'asc' ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />
                      )}
                    </div>
                  </th>
                  <th className="text-center py-3 px-4 text-sm font-medium text-gray-400">Estado</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-400">Acciones</th>
                </tr>
              </thead>
              <tbody>
                {filteredInterviews.map((interview, index) => (
                  <tr 
                    key={interview.id}
                    className={`border-b border-slate-700/50 hover:bg-slate-700/30 cursor-pointer transition-colors ${
                      index % 2 === 0 ? 'bg-slate-800/20' : ''
                    }`}
                    onClick={() => navigate(
                      interview.estado === 'completed' ? `/resultados-monet/${interview.id}` : `/entrevista/${interview.id}`
                    )}
                  >
                    <td className="py-4 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white font-bold shadow-lg">
                          {interview.candidato?.charAt(0)?.toUpperCase() || 'C'}
                        </div>
                        <div>
                          <p className="font-medium text-white">{interview.candidato}</p>
                          <p className="text-sm text-gray-400">{interview.empresa}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-4 px-4">
                      <span className="px-3 py-1 bg-blue-500/20 text-blue-300 rounded-full text-xs font-medium">
                        {interview.puesto}
                      </span>
                    </td>
                    <td className="py-4 px-4 text-gray-300 text-sm">
                      {new Date(interview.fecha).toLocaleDateString('es-CL', {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </td>
                    <td className="py-4 px-4 text-center">
                      {getScoreDisplay(interview.score)}
                    </td>
                    <td className="py-4 px-4 text-center">
                      {getStatusBadge(interview.estado)}
                    </td>
                    <td className="py-4 px-4 text-right">
                      <Link
                        to={interview.estado === 'completed' ? `/resultados-monet/${interview.id}` : `/entrevista/${interview.id}`}
                        className="text-blue-400 hover:text-blue-300 text-sm font-medium"
                        onClick={(e) => e.stopPropagation()}
                      >
                        {interview.estado === 'completed' ? 'Ver resultados' : 'Continuar'}
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link to="/entrevista/nueva" className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6 hover:border-blue-500/50 transition-all group">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-blue-500/20 group-hover:bg-blue-500/30 transition-colors">
              <UserPlus className="w-6 h-6 text-blue-400" />
            </div>
            <div>
              <h3 className="font-semibold text-white">Nueva Entrevista</h3>
              <p className="text-sm text-gray-400">Crear nueva sesiÃ³n</p>
            </div>
          </div>
        </Link>

        <Link to="/candidatos" className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6 hover:border-green-500/50 transition-all group">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-green-500/20 group-hover:bg-green-500/30 transition-colors">
              <Users className="w-6 h-6 text-green-400" />
            </div>
            <div>
              <h3 className="font-semibold text-white">Ver Candidatos</h3>
              <p className="text-sm text-gray-400">Gestionar evaluados</p>
            </div>
          </div>
        </Link>

        <Link to="/perfiles" className="bg-slate-800/50 backdrop-blur border border-slate-700 rounded-xl p-6 hover:border-purple-500/50 transition-all group">
          <div className="flex items-center gap-4">
            <div className="p-3 rounded-xl bg-purple-500/20 group-hover:bg-purple-500/30 transition-colors">
              <FileText className="w-6 h-6 text-purple-400" />
            </div>
            <div>
              <h3 className="font-semibold text-white">Perfiles de Puesto</h3>
              <p className="text-sm text-gray-400">Configurar puestos</p>
            </div>
          </div>
        </Link>
      </div>
    </div>
  );
};

export default Dashboard;