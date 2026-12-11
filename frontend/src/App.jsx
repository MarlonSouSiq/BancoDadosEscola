import React from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { CssBaseline, ThemeProvider } from '@mui/material'
import theme from './theme'
import { AuthProvider, useAuth } from './context/AuthContext'
import AppShell from './components/AppShell'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import CursosPage from './pages/CursosPage'
import SeriesPage from './pages/SeriesPage'
import TurmasPage from './pages/TurmasPage'
import DisciplinasPage from './pages/DisciplinasPage'
import ConteudosPage from './pages/ConteudosPage'
import ProfessoresPage from './pages/ProfessoresPage'
import AlunosPage from './pages/AlunosPage'
import MatriculasPage from './pages/MatriculasPage'
import NotasPage from './pages/NotasPage'
import FrequenciaPage from './pages/FrequenciaPage'
import FinanceiroPage from './pages/FinanceiroPage'
import RelatoriosPage from './pages/RelatoriosPage'
import AdminPage from './pages/AdminPage'

function ProtectedRoute({ children }) {
  const { user } = useAuth()
  if (!user) {
    return <Navigate to="/login" replace />
  }
  return <AppShell>{children}</AppShell>
}

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
            <Route path="/cursos" element={<ProtectedRoute><CursosPage /></ProtectedRoute>} />
            <Route path="/series" element={<ProtectedRoute><SeriesPage /></ProtectedRoute>} />
            <Route path="/turmas" element={<ProtectedRoute><TurmasPage /></ProtectedRoute>} />
            <Route path="/disciplinas" element={<ProtectedRoute><DisciplinasPage /></ProtectedRoute>} />
            <Route path="/conteudos" element={<ProtectedRoute><ConteudosPage /></ProtectedRoute>} />
            <Route path="/professores" element={<ProtectedRoute><ProfessoresPage /></ProtectedRoute>} />
            <Route path="/alunos" element={<ProtectedRoute><AlunosPage /></ProtectedRoute>} />
            <Route path="/matriculas" element={<ProtectedRoute><MatriculasPage /></ProtectedRoute>} />
            <Route path="/historico" element={<ProtectedRoute><MatriculasPage modoHistorico /></ProtectedRoute>} />
            <Route path="/notas" element={<ProtectedRoute><NotasPage /></ProtectedRoute>} />
            <Route path="/frequencia" element={<ProtectedRoute><FrequenciaPage /></ProtectedRoute>} />
            <Route path="/financeiro/mensalidades" element={<ProtectedRoute><FinanceiroPage filtroInicial="todos" /></ProtectedRoute>} />
            <Route path="/financeiro/recebimentos" element={<ProtectedRoute><FinanceiroPage filtroInicial="recebimentos" /></ProtectedRoute>} />
            <Route path="/financeiro/inadimplencia" element={<ProtectedRoute><FinanceiroPage filtroInicial="inadimplencia" /></ProtectedRoute>} />
            <Route path="/relatorios" element={<ProtectedRoute><RelatoriosPage /></ProtectedRoute>} />
            <Route path="/admin/usuarios" element={<ProtectedRoute><AdminPage secao="usuarios" /></ProtectedRoute>} />
            <Route path="/admin/permissoes" element={<ProtectedRoute><AdminPage secao="permissoes" /></ProtectedRoute>} />
            <Route path="/admin/backup" element={<ProtectedRoute><AdminPage secao="backup" /></ProtectedRoute>} />
            <Route path="/admin/configuracoes" element={<ProtectedRoute><AdminPage secao="configuracoes" /></ProtectedRoute>} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}
