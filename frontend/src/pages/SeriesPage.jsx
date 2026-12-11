import React, { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  IconButton,
  MenuItem,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
} from '@mui/material'
import { Add, Delete, Edit } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

export default function SeriesPage() {
  const { hasPermission } = useAuth()
  const [series, setSeries] = useState([])
  const [cursos, setCursos] = useState([])
  const [cursoFiltro, setCursoFiltro] = useState('')
  const [open, setOpen] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState({ curso_id: '', nome: '1º Ano', ordem: 1 })
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api
      .get('/api/series', { params: cursoFiltro ? { curso_id: cursoFiltro } : {} })
      .then((res) => setSeries(res.data))
    api.get('/api/cursos').then((res) => setCursos(res.data))
  }

  useEffect(() => {
    carregar()
  }, [cursoFiltro])

  const salvar = async (e) => {
    e.preventDefault()
    try {
      const payload = { ...form, curso_id: Number(form.curso_id), ordem: Number(form.ordem) }
      if (editId) {
        await api.put(`/api/series/${editId}`, payload)
      } else {
        await api.post('/api/series', payload)
      }
      setMsg({ type: 'success', text: 'Série salva com sucesso!' })
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar série.' })
    }
  }

  const excluir = async (id) => {
    if (!window.confirm('Excluir esta série?')) return
    try {
      await api.delete(`/api/series/${id}`)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao excluir.' })
    }
  }

  return (
    <Box>
      <PageHeader
        title="Cadastro de Séries"
        subtitle="Módulo 2 — Organização das séries por curso (1º Ano, 2º Ano, 3º Ano)"
        actions={
          hasPermission('series', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setEditId(null)
                setForm({ curso_id: cursos[0]?.id || '', nome: '1º Ano', ordem: 1 })
                setOpen(true)
              }}
            >
              Nova Série
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <TextField
          select
          size="small"
          label="Filtrar por Curso"
          value={cursoFiltro}
          onChange={(e) => setCursoFiltro(e.target.value)}
          sx={{ minWidth: 260 }}
        >
          <MenuItem value="">Todos os Cursos</MenuItem>
          {cursos.map((c) => (
            <MenuItem key={c.id} value={c.id}>{c.sigla} — {c.nome}</MenuItem>
          ))}
        </TextField>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Curso</TableCell>
                <TableCell>Ordem</TableCell>
                <TableCell>Série</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {series.map((s) => (
                <TableRow key={s.id} hover>
                  <TableCell>{s.id}</TableCell>
                  <TableCell>{s.curso_sigla} — {s.curso_nome}</TableCell>
                  <TableCell>{s.ordem}º</TableCell>
                  <TableCell sx={{ fontWeight: 600 }}>{s.nome}</TableCell>
                  <TableCell align="right">
                    {hasPermission('series', 'editar') && (
                      <IconButton
                        size="small"
                        color="primary"
                        onClick={() => {
                          setEditId(s.id)
                          setForm({ curso_id: s.curso_id, nome: s.nome, ordem: s.ordem })
                          setOpen(true)
                        }}
                      >
                        <Edit fontSize="small" />
                      </IconButton>
                    )}
                    {hasPermission('series', 'excluir') && (
                      <IconButton size="small" color="error" onClick={() => excluir(s.id)}>
                        <Delete fontSize="small" />
                      </IconButton>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="xs" fullWidth>
        <DialogTitle>{editId ? 'Editar Série' : 'Nova Série'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  select
                  label="Curso"
                  value={form.curso_id}
                  onChange={(e) => setForm({ ...form, curso_id: e.target.value })}
                  fullWidth
                  required
                >
                  {cursos.map((c) => (
                    <MenuItem key={c.id} value={c.id}>{c.nome}</MenuItem>
                  ))}
                </TextField>
              </Grid>
              <Grid item xs={8}>
                <TextField
                  label="Nome da Série"
                  value={form.nome}
                  onChange={(e) => setForm({ ...form, nome: e.target.value })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={4}>
                <TextField
                  label="Ordem"
                  type="number"
                  value={form.ordem}
                  onChange={(e) => setForm({ ...form, ordem: e.target.value })}
                  fullWidth
                  required
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpen(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Salvar</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
