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
        background: 'linear-gradient(135deg, #CBD1DA 0%, #DCE0E6 55%, #CFD5DE 100%)',
        py: 4,
      }}
    >
      <Container maxWidth="xs">
        <Card sx={{ p: 1.5, boxShadow: '0 12px 32px rgba(30, 36, 43, 0.12)' }}>
          <CardContent>
            <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
              <Avatar sx={{ bgcolor: 'primary.main', width: 56, height: 56, mb: 1.5 }}>
                <SchoolIcon fontSize="large" />
              </Avatar>
              <Typography variant="h5" color="primary.dark" align="center">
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

            <Box sx={{ mt: 3, p: 1.5, borderRadius: 2, bgcolor: '#E9ECF0', border: '1px solid #C7CDD6' }}>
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
