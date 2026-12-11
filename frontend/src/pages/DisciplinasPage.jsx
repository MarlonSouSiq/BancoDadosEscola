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

export default function DisciplinasPage() {
  const { hasPermission } = useAuth()
  const [disciplinas, setDisciplinas] = useState([])
  const [cursos, setCursos] = useState([])
  const [series, setSeries] = useState([])
  const [open, setOpen] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState({
    curso_id: '',
    serie_id: '',
    nome: '',
    sigla: '',
    carga_horaria: 80,
    tipo: 'Técnica',
    status: 'Ativa',
  })
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api.get('/api/disciplinas').then((r) => setDisciplinas(r.data))
    api.get('/api/cursos').then((r) => setCursos(r.data))
    api.get('/api/series').then((r) => setSeries(r.data))
  }

  useEffect(() => {
    carregar()
  }, [])

  const seriesDoCurso = series.filter((s) => Number(s.curso_id) === Number(form.curso_id))

  const salvar = async (e) => {
    e.preventDefault()
    try {
      const payload = {
        ...form,
        curso_id: Number(form.curso_id),
        serie_id: Number(form.serie_id),
        carga_horaria: Number(form.carga_horaria),
      }
      if (editId) {
        await api.put(`/api/disciplinas/${editId}`, payload)
      } else {
        await api.post('/api/disciplinas', payload)
      }
      setMsg({ type: 'success', text: 'Disciplina salva com sucesso!' })
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar disciplina.' })
    }
  }

  const excluir = async (id) => {
    if (!window.confirm('Excluir disciplina?')) return
    await api.delete(`/api/disciplinas/${id}`)
    carregar()
  }

  return (
    <Box>
      <PageHeader
        title="Cadastro de Disciplinas"
        subtitle="Módulo 6 — Matriz curricular por curso e série"
        actions={
          hasPermission('disciplinas', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setEditId(null)
                setForm({
                  curso_id: cursos[0]?.id || '',
                  serie_id: '',
                  nome: '',
                  sigla: '',
                  carga_horaria: 80,
                  tipo: 'Técnica',
                  status: 'Ativa',
                })
                setOpen(true)
              }}
            >
              Nova Disciplina
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Sigla</TableCell>
                <TableCell>Disciplina</TableCell>
                <TableCell>Curso</TableCell>
                <TableCell>Série</TableCell>
                <TableCell>Carga Horária</TableCell>
                <TableCell>Tipo</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {disciplinas.map((d) => (
                <TableRow key={d.id} hover>
                  <TableCell><Chip size="small" label={d.sigla} variant="outlined" color="primary" /></TableCell>
                  <TableCell sx={{ fontWeight: 600 }}>{d.nome}</TableCell>
                  <TableCell>{d.curso_nome}</TableCell>
                  <TableCell>{d.serie_nome}</TableCell>
                  <TableCell>{d.carga_horaria}h</TableCell>
                  <TableCell>{d.tipo}</TableCell>
                  <TableCell>
                    <Chip size="small" label={d.status} color={d.status === 'Ativa' ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell align="right">
                    {hasPermission('disciplinas', 'editar') && (
                      <IconButton
                        size="small"
                        color="primary"
                        onClick={() => {
                          setEditId(d.id)
                          setForm({
                            curso_id: d.curso_id,
                            serie_id: d.serie_id,
                            nome: d.nome,
                            sigla: d.sigla,
                            carga_horaria: d.carga_horaria,
                            tipo: d.tipo,
                            status: d.status,
                          })
                          setOpen(true)
                        }}
                      >
                        <Edit fontSize="small" />
                      </IconButton>
                    )}
                    {hasPermission('disciplinas', 'excluir') && (
                      <IconButton size="small" color="error" onClick={() => excluir(d.id)}>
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
        <DialogTitle>{editId ? 'Editar Disciplina' : 'Nova Disciplina'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6}>
                <TextField
                  select
                  label="Curso"
                  value={form.curso_id}
                  onChange={(e) => setForm({ ...form, curso_id: e.target.value, serie_id: '' })}
                  fullWidth
                  required
                >
                  {cursos.map((c) => <MenuItem key={c.id} value={c.id}>{c.nome}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  select
                  label="Série"
                  value={form.serie_id}
                  onChange={(e) => setForm({ ...form, serie_id: e.target.value })}
                  fullWidth
                  required
                >
                  {seriesDoCurso.map((s) => <MenuItem key={s.id} value={s.id}>{s.nome}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={8}>
                <TextField
                  label="Nome da Disciplina"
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
              <Grid item xs={6} sm={4}>
                <TextField
                  label="Carga Horária"
                  type="number"
                  value={form.carga_horaria}
                  onChange={(e) => setForm({ ...form, carga_horaria: e.target.value })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  select
                  label="Tipo"
                  value={form.tipo}
                  onChange={(e) => setForm({ ...form, tipo: e.target.value })}
                  fullWidth
                >
                  <MenuItem value="Técnica">Técnica</MenuItem>
                  <MenuItem value="Núcleo Comum">Núcleo Comum</MenuItem>
                </TextField>
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField
                  select
                  label="Status"
                  value={form.status}
                  onChange={(e) => setForm({ ...form, status: e.target.value })}
                  fullWidth
                >
                  <MenuItem value="Ativa">Ativa</MenuItem>
                  <MenuItem value="Inativa">Inativa</MenuItem>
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
