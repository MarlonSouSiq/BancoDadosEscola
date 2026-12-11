import React, { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  Chip,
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

const EMPTY_FORM = {
  nome: '',
  sigla: '',
  descricao: '',
  duracao_anos: 3,
  turno: 'Manhã',
  carga_horaria_total: 3000,
  status: 'Ativo',
}

export default function CursosPage() {
  const { hasPermission } = useAuth()
  const [cursos, setCursos] = useState([])
  const [busca, setBusca] = useState('')
  const [open, setOpen] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api
      .get('/api/cursos', { params: busca ? { busca } : {} })
      .then((res) => setCursos(res.data))
      .catch(() => setMsg({ type: 'error', text: 'Erro ao carregar cursos.' }))
  }

  useEffect(() => {
    carregar()
  }, [])

  const abrirNovo = () => {
    setEditId(null)
    setForm(EMPTY_FORM)
    setOpen(true)
  }

  const abrirEdicao = (curso) => {
    setEditId(curso.id)
    setForm({
      nome: curso.nome,
      sigla: curso.sigla,
      descricao: curso.descricao || '',
      duracao_anos: curso.duracao_anos,
      turno: curso.turno,
      carga_horaria_total: curso.carga_horaria_total,
      status: curso.status,
    })
    setOpen(true)
  }

  const salvar = async (e) => {
    e.preventDefault()
    try {
      if (editId) {
        await api.put(`/api/cursos/${editId}`, form)
        setMsg({ type: 'success', text: 'Curso atualizado com sucesso!' })
      } else {
        await api.post('/api/cursos', form)
        setMsg({ type: 'success', text: 'Curso cadastrado com sucesso!' })
      }
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar curso.' })
    }
  }

  const excluir = async (id) => {
    if (!window.confirm('Deseja realmente excluir este curso?')) return
    try {
      await api.delete(`/api/cursos/${id}`)
      setMsg({ type: 'success', text: 'Curso excluído.' })
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao excluir curso.' })
    }
  }

  return (
    <Box>
      <PageHeader
        title="Cadastro de Cursos"
        subtitle="Módulo 1 — Gestão dos cursos técnicos, duração, turnos e carga horária"
        actions={
          hasPermission('cursos', 'criar') && (
            <Button variant="contained" startIcon={<Add />} onClick={abrirNovo}>
              Novo Curso
            </Button>
          )
        }
      />

      {msg.text && (
        <Alert severity={msg.type} onClose={() => setMsg({ type: '', text: '' })} sx={{ mb: 2 }}>
          {msg.text}
        </Alert>
      )}

      <Card sx={{ mb: 2, p: 2 }}>
        <Box sx={{ display: 'flex', gap: 1.5, flexWrap: 'wrap' }}>
          <TextField
            size="small"
            label="Buscar por nome ou sigla"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            sx={{ minWidth: 260, flexGrow: 1 }}
          />
          <Button variant="outlined" onClick={carregar}>
            Consultar
          </Button>
        </Box>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Sigla</TableCell>
                <TableCell>Nome do Curso</TableCell>
                <TableCell>Duração</TableCell>
                <TableCell>Turno</TableCell>
                <TableCell>Carga Horária</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {cursos.map((c) => (
                <TableRow key={c.id} hover>
                  <TableCell>{c.id}</TableCell>
                  <TableCell>
                    <Chip label={c.sigla} size="small" color="primary" variant="outlined" />
                  </TableCell>
                  <TableCell sx={{ fontWeight: 600 }}>{c.nome}</TableCell>
                  <TableCell>{c.duracao_anos} ano(s)</TableCell>
                  <TableCell>{c.turno}</TableCell>
                  <TableCell>{c.carga_horaria_total}h</TableCell>
                  <TableCell>
                    <Chip
                      label={c.status}
                      size="small"
                      color={c.status === 'Ativo' ? 'success' : 'default'}
                    />
                  </TableCell>
                  <TableCell align="right">
                    {hasPermission('cursos', 'editar') && (
                      <IconButton size="small" color="primary" onClick={() => abrirEdicao(c)}>
                        <Edit fontSize="small" />
                      </IconButton>
                    )}
                    {hasPermission('cursos', 'excluir') && (
                      <IconButton size="small" color="error" onClick={() => excluir(c.id)}>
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

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>{editId ? 'Editar Curso' : 'Novo Curso'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={8}>
                <TextField
                  label="Nome do Curso"
                  value={form.nome}
                  onChange={(e) => setForm({ ...form, nome: e.target.value })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  label="Sigla"
                  value={form.sigla}
                  onChange={(e) => setForm({ ...form, sigla: e.target.value.toUpperCase() })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Descrição"
                  value={form.descricao}
                  onChange={(e) => setForm({ ...form, descricao: e.target.value })}
                  fullWidth
                  multiline
                  rows={2}
                />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  label="Duração (Anos)"
                  type="number"
                  value={form.duracao_anos}
                  onChange={(e) => setForm({ ...form, duracao_anos: Number(e.target.value) })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  select
                  label="Turno"
                  value={form.turno}
                  onChange={(e) => setForm({ ...form, turno: e.target.value })}
                  fullWidth
                >
                  {['Manhã', 'Tarde', 'Noite', 'Integral'].map((t) => (
                    <MenuItem key={t} value={t}>{t}</MenuItem>
                  ))}
                </TextField>
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  label="Carga Horária Total"
                  type="number"
                  value={form.carga_horaria_total}
                  onChange={(e) => setForm({ ...form, carga_horaria_total: Number(e.target.value) })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  select
                  label="Status"
                  value={form.status}
                  onChange={(e) => setForm({ ...form, status: e.target.value })}
                  fullWidth
                >
                  <MenuItem value="Ativo">Ativo</MenuItem>
                  <MenuItem value="Inativo">Inativo</MenuItem>
                </TextField>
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
