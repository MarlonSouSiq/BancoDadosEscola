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
  Tooltip,
  Typography,
} from '@mui/material'
import {
  Add,
  Cancel as CancelIcon,
  GroupWork,
  People,
  PictureAsPdf,
  Print,
  TableView,
} from '@mui/icons-material'
import api, { downloadProtectedFile } from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

export default function TurmasPage() {
  const { hasPermission } = useAuth()
  const [turmas, setTurmas] = useState([])
  const [cursos, setCursos] = useState([])
  const [series, setSeries] = useState([])
  const [professores, setProfessores] = useState([])
  const [disciplinas, setDisciplinas] = useState([])

  const [openAbrir, setOpenAbrir] = useState(false)
  const [form, setForm] = useState({
    curso_id: '',
    serie_id: '',
    ano_letivo: 2026,
    nome: '',
    turno: 'Manhã',
    max_alunos: 40,
  })

  const [gradeTurma, setGradeTurma] = useState(null)
  const [turmaDiscs, setTurmaDiscs] = useState([])
  const [assignForm, setAssignForm] = useState({ disciplina_id: '', professor_id: '' })

  const [alunosModalTurma, setAlunosModalTurma] = useState(null)
  const [alunosTurma, setAlunosTurma] = useState([])
  const [alunosBusca, setAlunosBusca] = useState('')
  const [carregandoAlunos, setCarregandoAlunos] = useState(false)

  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api.get('/api/turmas').then((r) => setTurmas(r.data))
    api.get('/api/cursos').then((r) => setCursos(r.data))
    api.get('/api/series').then((r) => setSeries(r.data))
    api.get('/api/professores').then((r) => setProfessores(r.data))
    api.get('/api/disciplinas').then((r) => setDisciplinas(r.data))
  }

  useEffect(() => {
    carregar()
  }, [])

  const seriesDoCurso = series.filter((s) => Number(s.curso_id) === Number(form.curso_id))

  const abrirTurma = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/turmas', {
        ...form,
        curso_id: Number(form.curso_id),
        serie_id: Number(form.serie_id),
        ano_letivo: Number(form.ano_letivo),
        max_alunos: Number(form.max_alunos),
        nome: form.nome || null,
      })
      setMsg({ type: 'success', text: 'Turma aberta com sucesso!' })
      setOpenAbrir(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao abrir turma.' })
    }
  }

  const cancelarTurma = async (id) => {
    if (!window.confirm('Deseja alterar o status desta turma para Cancelada?')) return
    try {
      await api.post(`/api/turmas/${id}/cancelar`)
      setMsg({ type: 'success', text: 'Turma cancelada.' })
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao cancelar turma.' })
    }
  }

  const abrirGrade = async (turma) => {
    setGradeTurma(turma)
    const r = await api.get(`/api/turmas/${turma.id}/disciplinas`)
    setTurmaDiscs(r.data)
  }

  const vincularProfessor = async (e) => {
    e.preventDefault()
    await api.post(`/api/turmas/${gradeTurma.id}/disciplinas`, {
      disciplina_id: Number(assignForm.disciplina_id),
      professor_id: assignForm.professor_id ? Number(assignForm.professor_id) : null,
    })
    const r = await api.get(`/api/turmas/${gradeTurma.id}/disciplinas`)
    setTurmaDiscs(r.data)
  }

  const abrirListaAlunos = async (turma) => {
    setAlunosModalTurma(turma)
    setAlunosBusca('')
    setCarregandoAlunos(true)
    try {
      const r = await api.get(`/api/turmas/${turma.id}/alunos`)
      setAlunosTurma(r.data)
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao carregar alunos da turma.' })
      setAlunosTurma([])
    } finally {
      setCarregandoAlunos(false)
    }
  }

  const alunosFiltrados = alunosTurma.filter((a) => {
    const q = alunosBusca.trim().toLowerCase()
    if (!q) return true
    return (
      a.nome_completo.toLowerCase().includes(q) ||
      a.matricula.toLowerCase().includes(q) ||
      (a.cpf || '').toLowerCase().includes(q)
    )
  })

  const salvarListaTurma = async (formato) => {
    if (!alunosModalTurma) return
    const ext = formato === 'pdf' ? 'pdf' : 'xlsx'
    try {
      await downloadProtectedFile(
        `/api/turmas/${alunosModalTurma.id}/alunos/exportar/${formato}`,
        `alunos_${alunosModalTurma.nome}.${ext}`
      )
      setMsg({
        type: 'success',
        text: `Lista da turma ${alunosModalTurma.nome} salva em ${formato.toUpperCase()}!`,
      })
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao exportar lista.' })
    }
  }

  const imprimirListaTurma = () => {
    if (!alunosModalTurma) return
    const escapeHtml = (str) =>
      String(str ?? '-')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')

    const linhas = alunosFiltrados
      .map(
        (a, idx) => `
        <tr>
          <td style="text-align:center;">${idx + 1}</td>
          <td>${escapeHtml(a.matricula)}</td>
          <td><strong>${escapeHtml(a.nome_completo)}</strong></td>
          <td>${escapeHtml(a.cpf)}</td>
          <td>${escapeHtml(a.whatsapp || a.telefone || '-')}</td>
          <td>${escapeHtml(a.email || '-')}</td>
          <td>${escapeHtml(a.status_matricula)}</td>
        </tr>`
      )
      .join('')

    const html = `
      <!doctype html>
      <html lang="pt-BR">
        <head>
          <meta charset="UTF-8" />
          <title>Lista de Alunos — ${escapeHtml(alunosModalTurma.nome)}</title>
          <style>
            body { font-family: Arial, Helvetica, sans-serif; color: #1E242B; margin: 24px; }
            h1 { font-size: 18px; margin: 0 0 4px; color: #2A3C50; }
            .meta { font-size: 12px; color: #4F5A66; margin-bottom: 16px; border-bottom: 2px solid #3F5873; padding-bottom: 8px; }
            table { width: 100%; border-collapse: collapse; font-size: 11px; }
            th, td { border: 1px solid #C7CDD6; padding: 6px 8px; text-align: left; }
            th { background-color: #3F5873; color: #FFFFFF; }
            tr:nth-child(even) td { background-color: #F4F5F7; }
            .footer { margin-top: 24px; font-size: 11px; color: #4F5A66; display: flex; justify-content: space-between; }
          </style>
        </head>
        <body>
          <h1>Lista Oficial de Alunos — Turma ${escapeHtml(alunosModalTurma.nome)}</h1>
          <div class="meta">
            <strong>Curso:</strong> ${escapeHtml(alunosModalTurma.curso_nome)} |
            <strong>Série:</strong> ${escapeHtml(alunosModalTurma.serie_nome)} |
            <strong>Ano Letivo:</strong> ${escapeHtml(alunosModalTurma.ano_letivo)} |
            <strong>Turno:</strong> ${escapeHtml(alunosModalTurma.turno)} |
            <strong>Total:</strong> ${alunosFiltrados.length} aluno(s)
          </div>
          <table>
            <thead>
              <tr>
                <th style="width:36px;text-align:center;">Nº</th>
                <th>Matrícula</th>
                <th>Nome Completo</th>
                <th>CPF</th>
                <th>Telefone / WhatsApp</th>
                <th>E-mail</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              ${linhas || '<tr><td colspan="7" style="text-align:center;">Nenhum aluno matriculado nesta turma.</td></tr>'}
            </tbody>
          </table>
          <div class="footer">
            <span>Emitido em ${new Date().toLocaleString('pt-BR')}</span>
            <span>Assinatura / Coordenação: ______________________________________</span>
          </div>
        </body>
      </html>
    `

    const iframe = document.createElement('iframe')
    iframe.style.position = 'fixed'
    iframe.style.right = '0'
    iframe.style.bottom = '0'
    iframe.style.width = '0'
    iframe.style.height = '0'
    iframe.style.border = '0'
    document.body.appendChild(iframe)
    const doc = iframe.contentWindow.document
    doc.open()
    doc.write(html)
    doc.close()
    iframe.contentWindow.focus()
    setTimeout(() => {
      iframe.contentWindow.print()
      setTimeout(() => iframe.remove(), 1000)
    }, 250)
  }

  return (
    <Box>
      <PageHeader
        title="Gerenciamento de Turmas"
        subtitle="Módulo 3 — Abertura de turmas por curso, série e ano letivo"
        actions={
          hasPermission('turmas', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setForm({
                  curso_id: cursos[0]?.id || '',
                  serie_id: '',
                  ano_letivo: 2026,
                  nome: '',
                  turno: 'Manhã',
                  max_alunos: 40,
                })
                setOpenAbrir(true)
              }}
            >
              Abrir Turma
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
                <TableCell>Turma</TableCell>
                <TableCell>Curso</TableCell>
                <TableCell>Série</TableCell>
                <TableCell>Ano Letivo</TableCell>
                <TableCell>Turno</TableCell>
                <TableCell>Alunos / Máx</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {turmas.map((t) => (
                <TableRow key={t.id} hover>
                  <TableCell sx={{ fontWeight: 700 }}>{t.nome}</TableCell>
                  <TableCell>{t.curso_nome}</TableCell>
                  <TableCell>{t.serie_nome}</TableCell>
                  <TableCell>{t.ano_letivo}</TableCell>
                  <TableCell>{t.turno}</TableCell>
                  <TableCell>{t.total_alunos} / {t.max_alunos}</TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={t.status}
                      color={t.status === 'Aberta' ? 'success' : t.status === 'Cancelada' ? 'error' : 'default'}
                    />
                  </TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    <Tooltip title="Listar Alunos da Turma">
                      <IconButton size="small" color="primary" onClick={() => abrirListaAlunos(t)}>
                        <People fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Disciplinas e Professores">
                      <IconButton size="small" color="secondary" onClick={() => abrirGrade(t)}>
                        <GroupWork fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    {hasPermission('turmas', 'editar') && t.status !== 'Cancelada' && (
                      <Tooltip title="Cancelar Turma">
                        <IconButton size="small" color="error" onClick={() => cancelarTurma(t.id)}>
                          <CancelIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Dialog open={openAbrir} onClose={() => setOpenAbrir(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Abrir Nova Turma</DialogTitle>
        <Box component="form" onSubmit={abrirTurma}>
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
                  {cursos.map((c) => <MenuItem key={c.id} value={c.id}>{c.sigla} — {c.nome}</MenuItem>)}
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
              <Grid item xs={6} sm={4}>
                <TextField
                  label="Ano Letivo"
                  type="number"
                  value={form.ano_letivo}
                  onChange={(e) => setForm({ ...form, ano_letivo: e.target.value })}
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
                  {['Manhã', 'Tarde', 'Noite', 'Integral'].map((t) => <MenuItem key={t} value={t}>{t}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField
                  label="Máx. Alunos"
                  type="number"
                  value={form.max_alunos}
                  onChange={(e) => setForm({ ...form, max_alunos: e.target.value })}
                  fullWidth
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Nome da Turma (opcional — ex: INFO-1A-2026)"
                  value={form.nome}
                  onChange={(e) => setForm({ ...form, nome: e.target.value.toUpperCase() })}
                  fullWidth
                  helperText="Deixe em branco para gerar automaticamente"
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenAbrir(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Abrir Turma</Button>
          </DialogActions>
        </Box>
      </Dialog>

      <Dialog open={Boolean(gradeTurma)} onClose={() => setGradeTurma(null)} maxWidth="md" fullWidth>
        <DialogTitle>Disciplinas e Professores — {gradeTurma?.nome}</DialogTitle>
        <DialogContent>
          <Box component="form" onSubmit={vincularProfessor} sx={{ display: 'flex', gap: 1.5, my: 1, flexWrap: 'wrap' }}>
            <TextField
              select
              size="small"
              label="Disciplina"
              value={assignForm.disciplina_id}
              onChange={(e) => setAssignForm({ ...assignForm, disciplina_id: e.target.value })}
              sx={{ minWidth: 220, flexGrow: 1 }}
              required
            >
              {disciplinas
                .filter((d) => d.curso_id === gradeTurma?.curso_id && d.serie_id === gradeTurma?.serie_id)
                .map((d) => <MenuItem key={d.id} value={d.id}>{d.nome}</MenuItem>)}
            </TextField>
            <TextField
              select
              size="small"
              label="Professor"
              value={assignForm.professor_id}
              onChange={(e) => setAssignForm({ ...assignForm, professor_id: e.target.value })}
              sx={{ minWidth: 220, flexGrow: 1 }}
            >
              <MenuItem value="">Sem professor</MenuItem>
              {professores.map((p) => <MenuItem key={p.id} value={p.id}>{p.nome}</MenuItem>)}
            </TextField>
            <Button type="submit" variant="contained">Vincular</Button>
          </Box>
          <Table size="small" sx={{ mt: 2 }}>
            <TableHead>
              <TableRow>
                <TableCell>Sigla</TableCell>
                <TableCell>Disciplina</TableCell>
                <TableCell>Professor</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {turmaDiscs.map((td) => (
                <TableRow key={td.id}>
                  <TableCell>{td.disciplina_sigla}</TableCell>
                  <TableCell>{td.disciplina_nome}</TableCell>
                  <TableCell>{td.professor_nome || 'Não atribuído'}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setGradeTurma(null)}>Fechar</Button>
        </DialogActions>
      </Dialog>

      {/* Modal Listar / Salvar / Imprimir Alunos da Turma */}
      <Dialog open={Boolean(alunosModalTurma)} onClose={() => setAlunosModalTurma(null)} maxWidth="md" fullWidth>
        <DialogTitle>
          Alunos da Turma — {alunosModalTurma?.nome}
        </DialogTitle>
        <DialogContent>
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: 1.5,
              mb: 2,
              mt: 0.5,
            }}
          >
            <Typography variant="body2" color="text.secondary">
              {alunosModalTurma?.curso_nome} • {alunosModalTurma?.serie_nome} • {alunosModalTurma?.turno} •{' '}
              <strong>{alunosFiltrados.length}</strong> aluno(s) listado(s)
            </Typography>
            <TextField
              size="small"
              label="Filtrar aluno (nome, matrícula ou CPF)"
              value={alunosBusca}
              onChange={(e) => setAlunosBusca(e.target.value)}
              sx={{ minWidth: 260 }}
            />
          </Box>

          <TableContainer sx={{ maxHeight: 380 }}>
            <Table size="small" stickyHeader>
              <TableHead>
                <TableRow>
                  <TableCell>Nº</TableCell>
                  <TableCell>Matrícula</TableCell>
                  <TableCell>Nome Completo</TableCell>
                  <TableCell>CPF</TableCell>
                  <TableCell>Telefone / WhatsApp</TableCell>
                  <TableCell>E-mail</TableCell>
                  <TableCell>Status</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {carregandoAlunos ? (
                  <TableRow>
                    <TableCell colSpan={7} align="center">Carregando alunos...</TableCell>
                  </TableRow>
                ) : alunosFiltrados.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={7} align="center">Nenhum aluno encontrado nesta turma.</TableCell>
                  </TableRow>
                ) : (
                  alunosFiltrados.map((a, idx) => (
                    <TableRow key={a.matricula_id} hover>
                      <TableCell>{idx + 1}</TableCell>
                      <TableCell sx={{ fontWeight: 700 }}>{a.matricula}</TableCell>
                      <TableCell>{a.nome_completo}</TableCell>
                      <TableCell>{a.cpf}</TableCell>
                      <TableCell>{a.whatsapp || a.telefone || '-'}</TableCell>
                      <TableCell>{a.email || '-'}</TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          label={a.status_matricula}
                          color={
                            a.status_matricula === 'Ativa' || a.status_matricula === 'Concluida'
                              ? 'success'
                              : a.status_matricula === 'Cancelada'
                              ? 'error'
                              : 'warning'
                          }
                        />
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2, flexWrap: 'wrap', gap: 1 }}>
          <Button
            variant="outlined"
            startIcon={<Print />}
            onClick={imprimirListaTurma}
            disabled={carregandoAlunos}
          >
            Imprimir Lista
          </Button>
          <Button
            variant="contained"
            color="error"
            startIcon={<PictureAsPdf />}
            onClick={() => salvarListaTurma('pdf')}
            disabled={carregandoAlunos}
          >
            Salvar PDF
          </Button>
          <Button
            variant="contained"
            color="success"
            startIcon={<TableView />}
            onClick={() => salvarListaTurma('excel')}
            disabled={carregandoAlunos}
          >
            Salvar Excel
          </Button>
          <Button onClick={() => setAlunosModalTurma(null)} sx={{ ml: 'auto' }}>
            Fechar
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}
