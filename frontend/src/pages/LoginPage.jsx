import React, { useState } from 'react'
import {
  Alert,
  Avatar,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  TextField,
  Typography,
} from '@mui/material'
import { School as SchoolIcon } from '@mui/icons-material'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function LoginPage() {
  const { login, loading } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('admin')
  const [senha, setSenha] = useState('admin123')
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await login(username, senha)
      navigate('/')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Falha ao autenticar.')
    }
  }

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        background: 'radial-gradient(circle at top, rgba(59, 130, 246, 0.14) 0%, #2f3640 60%)',
        py: 4,
      }}
    >
      <Container maxWidth="xs">
        <Card sx={{ p: 1.5, boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.5)' }}>
          <CardContent>
            <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
              <Avatar
                sx={{
                  background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
                  boxShadow: '0 4px 14px rgba(59, 130, 246, 0.4)',
                  color: '#ffffff',
                  width: 56,
                  height: 56,
                  mb: 1.5,
                  borderRadius: '14px',
                }}
              >
                <SchoolIcon fontSize="large" />
              </Avatar>
              <Typography
                variant="h5"
                align="center"
                sx={{
                  background: 'linear-gradient(to right, #f8fafc, #94a3b8)',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                }}
              >
                Gestão Escolar Técnica
              </Typography>
              <Typography variant="body2" color="text.secondary" align="center" sx={{ mt: 0.5 }}>
                Acesse o ERP Educacional com suas credenciais
              </Typography>
            </Box>

            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            <Box component="form" onSubmit={handleSubmit} sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              <TextField
                label="Usuário ou E-mail"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                fullWidth
                required
                autoFocus
              />
              <TextField
                label="Senha"
                type="password"
                value={senha}
                onChange={(e) => setSenha(e.target.value)}
                fullWidth
                required
              />
              <Button type="submit" variant="contained" size="large" disabled={loading} fullWidth>
                {loading ? 'Entrando...' : 'Entrar no Sistema'}
              </Button>
            </Box>

            <Box sx={{ mt: 3, p: 1.5, borderRadius: 2, bgcolor: '#313843', border: '1px solid #545e6e' }}>
              <Typography variant="caption" color="text.secondary" display="block">
                Acesso inicial padrão: <strong>admin</strong> / <strong>admin123</strong>
              </Typography>
              <Typography variant="caption" color="text.secondary" display="block">
                Professor demo: <strong>carlos.prof</strong> / <strong>prof123</strong>
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Container>
    </Box>
  )
}
