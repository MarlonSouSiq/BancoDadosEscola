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
  MenuItem,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
} from '@mui/material'
import { Add, Autorenew } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

export default function MatriculasPage({ modoHistorico = false }) {
  const { hasPermission } = useAuth()
  const [matriculas, setMatriculas] = useState([])
  const [alunos, setAlunos] = useState([])
  const [turmas, setTurmas] = useState([])
  const [alunoFiltro, setAlunoFiltro] = useState('')
  const [openMat, setOpenMat] = useState(false)
  const [openRemat, setOpenRemat] = useState(null)
  const [novaTurmaId, setNovaTurmaId] = useState('')
  const [form, setForm] = useState({ aluno_id: '', turma_id: '', observacoes: '' })
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api
      .get('/api/matriculas', { params: alunoFiltro ? { aluno_id: alunoFiltro } : {} })
      .then((r) => setMatriculas(r.data))
    api.get('/api/alunos').then((r) => setAlunos(r.data))
    api.get('/api/turmas').then((r) => setTurmas(r.data))
  }

  useEffect(() => {
    carregar()
  }, [alunoFiltro])

  const matricular = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/matriculas', {
        aluno_id: Number(form.aluno_id),
        turma_id: Number(form.turma_id),
        observacoes: form.observacoes || null,
      })
      setMsg({ type: 'success', text: 'Matrícula realizada com sucesso!' })
      setOpenMat(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao matricular.' })
    }
  }

  const alterarStatus = async (id, status) => {
    if (!window.confirm(`Alterar matrícula #${id} para ${status}?`)) return
    try {
      await api.post(`/api/matriculas/${id}/alterar-status`, { status })
      setMsg({ type: 'success', text: `Matrícula atualizada para ${status}.` })
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao atualizar.' })
    }
  }

  const rematricular = async (e) => {
    e.preventDefault()
    try {
      await api.post(`/api/matriculas/${openRemat.id}/rematricular`, { nova_turma_id: Number(novaTurmaId) })
      setMsg({ type: 'success', text: 'Rematrícula concluída!' })
      setOpenRemat(null)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao rematricular.' })
    }
  }

  return (
    <Box>
      <PageHeader
        title={modoHistorico ? 'Histórico Escolar dos Alunos' : 'Controle de Matrículas'}
        subtitle="Módulo 5 — Matricular, rematricular, transferir, trancar, cancelar e acompanhar histórico"
        actions={
          !modoHistorico &&
          hasPermission('matriculas', 'criar') && (
            <Button variant="contained" startIcon={<Add />} onClick={() => setOpenMat(true)}>
              Nova Matrícula
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <TextField
          select
          size="small"
          label="Filtrar por Aluno"
          value={alunoFiltro}
          onChange={(e) => setAlunoFiltro(e.target.value)}
          sx={{ minWidth: 280 }}
        >
          <MenuItem value="">Todos os Alunos</MenuItem>
          {alunos.map((a) => (
            <MenuItem key={a.id} value={a.id}>{a.matricula} — {a.nome_completo}</MenuItem>
          ))}
        </TextField>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Matrícula</TableCell>
                <TableCell>Aluno</TableCell>
                <TableCell>Curso</TableCell>
                <TableCell>Série</TableCell>
                <TableCell>Turma</TableCell>
                <TableCell>Ano</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Situação Final</TableCell>
                {!modoHistorico && <TableCell align="right">Ações</TableCell>}
              </TableRow>
            </TableHead>
            <TableBody>
              {matriculas.map((m) => (
                <TableRow key={m.id} hover>
                  <TableCell sx={{ fontWeight: 700 }}>{m.aluno_matricula}</TableCell>
                  <TableCell>{m.aluno_nome}</TableCell>
                  <TableCell>{m.curso_nome}</TableCell>
                  <TableCell>{m.serie_nome}</TableCell>
                  <TableCell>{m.turma_nome}</TableCell>
                  <TableCell>{m.ano_letivo}</TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={m.status}
                      color={m.status === 'Ativa' || m.status === 'Concluida' ? 'success' : m.status === 'Cancelada' ? 'error' : 'warning'}
                    />
                  </TableCell>
                  <TableCell>{m.situacao_final || 'Cursando'}</TableCell>
                  {!modoHistorico && (
                    <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                      {hasPermission('matriculas', 'criar') && (
                        <Button
                          size="small"
                          startIcon={<Autorenew />}
                          onClick={() => {
                            setOpenRemat(m)
                            setNovaTurmaId('')
                          }}
                        >
                          Rematricular
                        </Button>
                      )}
                      {hasPermission('matriculas', 'editar') && (
                        <>
                          <Button size="small" onClick={() => alterarStatus(m.id, 'Transferida')}>Transferir</Button>
                          <Button size="small" color="warning" onClick={() => alterarStatus(m.id, 'Trancada')}>Trancar</Button>
                          <Button size="small" color="error" onClick={() => alterarStatus(m.id, 'Cancelada')}>Cancelar</Button>
                        </>
                      )}
                    </TableCell>
                  )}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Dialog open={openMat} onClose={() => setOpenMat(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Matricular Aluno</DialogTitle>
        <Box component="form" onSubmit={matricular}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField select label="Aluno" value={form.aluno_id} onChange={(e) => setForm({ ...form, aluno_id: e.target.value })} fullWidth required>
                  {alunos.map((a) => <MenuItem key={a.id} value={a.id}>{a.matricula} — {a.nome_completo}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12}>
                <TextField select label="Turma Aberta" value={form.turma_id} onChange={(e) => setForm({ ...form, turma_id: e.target.value })} fullWidth required>
                  {turmas.filter((t) => t.status === 'Aberta').map((t) => (
                    <MenuItem key={t.id} value={t.id}>{t.nome} ({t.curso_nome} - {t.serie_nome})</MenuItem>
                  ))}
                </TextField>
              </Grid>
              <Grid item xs={12}>
                <TextField label="Observações" value={form.observacoes} onChange={(e) => setForm({ ...form, observacoes: e.target.value })} fullWidth multiline rows={2} />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenMat(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Confirmar Matrícula</Button>
          </DialogActions>
        </Box>
      </Dialog>

      <Dialog open={Boolean(openRemat)} onClose={() => setOpenRemat(null)} maxWidth="xs" fullWidth>
        <DialogTitle>Rematricular — {openRemat?.aluno_nome}</DialogTitle>
        <Box component="form" onSubmit={rematricular}>
          <DialogContent>
            <TextField select label="Nova Turma" value={novaTurmaId} onChange={(e) => setNovaTurmaId(e.target.value)} fullWidth required>
              {turmas.filter((t) => t.status === 'Aberta').map((t) => (
                <MenuItem key={t.id} value={t.id}>{t.nome} ({t.serie_nome})</MenuItem>
              ))}
            </TextField>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenRemat(null)}>Cancelar</Button>
            <Button type="submit" variant="contained">Rematricular</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
