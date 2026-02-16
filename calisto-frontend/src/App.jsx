import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import NuevaEntrevista from './pages/NuevaEntrevista';
import EntrevistaActiva from './pages/EntrevistaActiva';
import Resultados from './pages/Resultados';
import ResultadosMONET from './pages/ResultadosMONET'; 
import Layout from './components/Layout';
import Perfiles from './pages/Perfiles';
import Candidatos from './pages/Candidatos';
import Login from './pages/Login';
import EntrevistaPublica from './components/EntrevistaPublica';
import GestionEnlaces from './pages/GestionEnlaces';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const verificarAuth = async () => {
      const token = localStorage.getItem('token');
      
      if (!token) {
        setIsAuthenticated(false);
        setIsLoading(false);
        return;
      }

      try {
        const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
        const response = await fetch(`${API_URL}/me`, {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });

        if (response.ok) {
          setIsAuthenticated(true);
        } else {
          localStorage.removeItem('token');
          setIsAuthenticated(false);
        }
      } catch (error) {
        console.error('Error verificando autenticación:', error);
        setIsAuthenticated(!!token);
      }
      
      setIsLoading(false);
    };

    verificarAuth();
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-400">Cargando Calisto IA...</p>
        </div>
      </div>
    );
  }

  return (
    <Router>
      <Routes>
        {/* Ruta pública para candidatos */}
        <Route path="/acceso/:accessToken" element={<EntrevistaPublica />} />
        
        {/* Login */}
        <Route 
          path="/login" 
          element={
            isAuthenticated ? 
              <Navigate to="/" replace /> : 
              <Login setIsAuthenticated={setIsAuthenticated} />
          } 
        />
        
        {/* Rutas protegidas */}
        {isAuthenticated ? (
          <Route path="/" element={<Layout setIsAuthenticated={setIsAuthenticated} />}>
            <Route index element={<Dashboard />} />
            <Route path="entrevista/nueva" element={<NuevaEntrevista />} />
            <Route path="entrevista/:sesionId" element={<EntrevistaActiva />} />
            <Route path="resultados/:sesionId" element={<Resultados />} />
            <Route path="resultados-monet/:sesionId" element={<ResultadosMONET />} /> 
            <Route path="perfiles" element={<Perfiles />} />
            <Route path="candidatos" element={<Candidatos />} />
            <Route path="gestion-enlaces" element={<GestionEnlaces />} />
          </Route>
        ) : (
          <Route path="*" element={<Navigate to="/login" replace />} />
        )}
      </Routes>
    </Router>
  );
}

export default App;