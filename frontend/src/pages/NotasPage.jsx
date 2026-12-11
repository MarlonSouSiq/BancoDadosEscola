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
  Typography,
} from '@mui/material'
import { AutoGraph, EditNote } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

export default function NotasPage() {
  const { hasPermission } = useAuth()
  const [turmas, setTurmas] = useState([])
  const [disciplinas, setDisciplinas] = useState([])
  const [matriculas, setMatriculas] = useState([])
  const [notas, setNotas] = useState([])
  const [turmaId, setTurmaId] = useState('')
  const [disciplinaId, setDisciplinaId] = useState('')

  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState({
    matricula_id: '',
    disciplina_id: '',
    aluno_nome: '',
    nota_b1: '',
    recuperacao_b1: '',
    nota_b2: '',
    recuperacao_b2: '',
    nota_b3: '',
    recuperacao_b3: '',
    nota_b4: '',
    recuperacao_b4: '',
    recuperacao_final: '',
  })
  const [msg, setMsg] = useState({ type: '', text: '' })

  useEffect(() => {
    api.get('/api/turmas').then((r) => {
      setTurmas(r.data)
      if (r.data.length) setTurmaId(r.data[0].id)
    })
    api.get('/api/disciplinas').then((r) => setDisciplinas(r.data))
  }, [])

  const carregarNotas = () => {
    if (!turmaId) return
    api.get('/api/matriculas', { params: { turma_id: turmaId } }).then((r) => setMatriculas(r.data))
    api
      .get('/api/notas', {
        params: { turma_id: turmaId, ...(disciplinaId ? { disciplina_id: disciplinaId } : {}) },
      })
      .then((r) => setNotas(r.data))
  }

  useEffect(() => {
    carregarNotas()
  }, [turmaId, disciplinaId])

  const turmaSelecionada = turmas.find((t) => Number(t.id) === Number(turmaId))
  const disciplinasTurma = disciplinas.filter(
    (d) =>
      turmaSelecionada &&
      d.curso_id === turmaSelecionada.curso_id &&
      d.serie_id === turmaSelecionada.serie_id
  )

  const abrirLancamento = (mat, notaExistente) => {
    const discTarget = disciplinaId || disciplinasTurma[0]?.id || ''
    if (!discTarget) {
      setMsg({ type: 'warning', text: 'Selecione uma disciplina para lançar notas.' })
      return
    }
    setForm({
      matricula_id: mat.id,
      disciplina_id: discTarget,
      aluno_nome: mat.aluno_nome,
      nota_b1: notaExistente?.nota_b1 ?? '',
      recuperacao_b1: notaExistente?.recuperacao_b1 ?? '',
      nota_b2: notaExistente?.nota_b2 ?? '',
      recuperacao_b2: notaExistente?.recuperacao_b2 ?? '',
      nota_b3: notaExistente?.nota_b3 ?? '',
      recuperacao_b3: notaExistente?.recuperacao_b3 ?? '',
      nota_b4: notaExistente?.nota_b4 ?? '',
      recuperacao_b4: notaExistente?.recuperacao_b4 ?? '',
      recuperacao_final: notaExistente?.recuperacao_final ?? '',
    })
    setModalOpen(true)
  }

  const salvarNota = async (e) => {
    e.preventDefault()
    const numOrNull = (v) => (v === '' || v === null ? null : Number(v))
    try {
      await api.post('/api/notas/lancar', {
        matricula_id: Number(form.matricula_id),
        disciplina_id: Number(form.disciplina_id),
        nota_b1: numOrNull(form.nota_b1),
        recuperacao_b1: numOrNull(form.recuperacao_b1),
        nota_b2: numOrNull(form.nota_b2),
        recuperacao_b2: numOrNull(form.recuperacao_b2),
        nota_b3: numOrNull(form.nota_b3),
        recuperacao_b3: numOrNull(form.recuperacao_b3),
        nota_b4: numOrNull(form.nota_b4),
        recuperacao_b4: numOrNull(form.recuperacao_b4),
        recuperacao_final: numOrNull(form.recuperacao_final),
      })
      setMsg({ type: 'success', text: 'Notas lançadas e médias calculadas com sucesso!' })
      setModalOpen(false)
      carregarNotas()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao lançar nota.' })
    }
  }

  const executarProgressao = async (matriculaId) => {
    try {
      const r = await api.post(`/api/notas/progressao/${matriculaId}`)
      setMsg({ type: 'info', text: `${r.data.aluno_nome}: ${r.data.mensagem}` })
      carregarNotas()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro na progressão automática.' })
    }
  }

  return (
    <Box>
      <PageHeader
        title="Lançamento de Notas e Progressão"
        subtitle="Módulo 9 — Cálculo automático de recuperações bimestrais, média anual, recuperação final e progressão"
      />

      {msg.text && <Alert severity={msg.type} onClose={() => setMsg({ type: '', text: '' })} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6} md={4}>
            <TextField select size="small" label="Turma" value={turmaId} onChange={(e) => { setTurmaId(e.target.value); setDisciplinaId('') }} fullWidth>
              {turmas.map((t) => <MenuItem key={t.id} value={t.id}>{t.nome}</MenuItem>)}
            </TextField>
          </Grid>
          <Grid item xs={12} sm={6} md={4}>
            <TextField select size="small" label="Disciplina" value={disciplinaId} onChange={(e) => setDisciplinaId(e.target.value)} fullWidth>
              <MenuItem value="">Todas da Turma</MenuItem>
              {disciplinasTurma.map((d) => <MenuItem key={d.id} value={d.id}>{d.sigla} — {d.nome}</MenuItem>)}
            </TextField>
          </Grid>
        </Grid>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Aluno</TableCell>
                <TableCell>Disciplina</TableCell>
                <TableCell>B1</TableCell>
                <TableCell>B2</TableCell>
                <TableCell>B3</TableCell>
                <TableCell>B4</TableCell>
                <TableCell>Nota Ano</TableCell>
                <TableCell>Rec. Final</TableCell>
                <TableCell>Final</TableCell>
                <TableCell>Freq %</TableCell>
                <TableCell>Resultado</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {matriculas.map((mat) => {
                const discAtual = disciplinaId || disciplinasTurma[0]?.id
                const nota = notas.find((n) => n.matricula_id === mat.id && (!discAtual || n.disciplina_id === Number(discAtual)))
                return (
                  <TableRow key={mat.id} hover>
                    <TableCell sx={{ fontWeight: 600 }}>{mat.aluno_nome}</TableCell>
                    <TableCell>{nota?.disciplina_nome || disciplinasTurma.find((d) => d.id === Number(discAtual))?.nome || '-'}</TableCell>
                    <TableCell>{nota?.nota_final_b1 ?? '-'}</TableCell>
                    <TableCell>{nota?.nota_final_b2 ?? '-'}</TableCell>
                    <TableCell>{nota?.nota_final_b3 ?? '-'}</TableCell>
                    <TableCell>{nota?.nota_final_b4 ?? '-'}</TableCell>
                    <TableCell>{nota?.nota_ano ?? '-'}</TableCell>
                    <TableCell>{nota?.recuperacao_final ?? '-'}</TableCell>
                    <TableCell sx={{ fontWeight: 700 }}>{nota?.nota_final_ano ?? '-'}</TableCell>
                    <TableCell>{nota?.percentual_frequencia != null ? `${nota.percentual_frequencia}%` : '-'}</TableCell>
                    <TableCell>
                      <Chip
                        size="small"
                        label={nota?.resultado_final || 'CURSANDO'}
                        color={
                          nota?.resultado_final === 'APROVADO'
                            ? 'success'
                            : nota?.resultado_final?.includes('REPROVADO')
                            ? 'error'
                            : 'default'
                        }
                      />
                    </TableCell>
                    <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                      {hasPermission('notas', 'lancar') && (
                        <Button size="small" startIcon={<EditNote />} onClick={() => abrirLancamento(mat, nota)}>
                          Lançar
                        </Button>
                      )}
                      {hasPermission('notas', 'progredir') && (
                        <Button size="small" color="secondary" startIcon={<AutoGraph />} onClick={() => executarProgressao(mat.id)}>
                          Progredir
                        </Button>
                      )}
                    </TableCell>
                  </TableRow>
                )
              })}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Dialog open={modalOpen} onClose={() => setModalOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Lançar Notas — {form.aluno_nome}</DialogTitle>
        <Box component="form" onSubmit={salvarNota}>
          <DialogContent>
            <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 2 }}>
              Regra automática: se Nota Bimestre &lt; 6 e existir Recuperação, prevalece a maior nota. Nota Ano &lt; 6 habilita Recuperação Final.
            </Typography>
            <Grid container spacing={2}>
              {[1, 2, 3, 4].map((bim) => (
                <React.Fragment key={bim}>
                  <Grid item xs={6}>
                    <TextField
                      label={`${bim}º Bimestre`}
                      type="number"
                      inputProps={{ step: '0.1', min: 0, max: 10 }}
                      value={form[`nota_b${bim}`]}
                      onChange={(e) => setForm({ ...form, [`nota_b${bim}`]: e.target.value })}
                      fullWidth
                    />
                  </Grid>
                  <Grid item xs={6}>
                    <TextField
                      label={`Recuperação B${bim}`}
                      type="number"
                      inputProps={{ step: '0.1', min: 0, max: 10 }}
                      value={form[`recuperacao_b${bim}`]}
                      onChange={(e) => setForm({ ...form, [`recuperacao_b${bim}`]: e.target.value })}
                      fullWidth
                      disabled={form[`nota_b${bim}`] === '' || Number(form[`nota_b${bim}`]) >= 6}
                    />
                  </Grid>
                </React.Fragment>
              ))}
              <Grid item xs={12}>
                <TextField
                  label="Recuperação Final (quando Nota Ano < 6)"
                  type="number"
                  inputProps={{ step: '0.1', min: 0, max: 10 }}
                  value={form.recuperacao_final}
                  onChange={(e) => setForm({ ...form, recuperacao_final: e.target.value })}
                  fullWidth
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setModalOpen(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Salvar e Calcular</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
