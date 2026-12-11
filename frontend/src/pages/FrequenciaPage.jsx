import React, { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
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
import { Save } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

const MESES = [
  { value: 1, label: 'Janeiro' },
  { value: 2, label: 'Fevereiro' },
  { value: 3, label: 'Março' },
  { value: 4, label: 'Abril' },
  { value: 5, label: 'Maio' },
  { value: 6, label: 'Junho' },
  { value: 7, label: 'Julho' },
  { value: 8, label: 'Agosto' },
  { value: 9, label: 'Setembro' },
  { value: 10, label: 'Outubro' },
  { value: 11, label: 'Novembro' },
  { value: 12, label: 'Dezembro' },
]

export default function FrequenciaPage() {
  const { hasPermission } = useAuth()
  const [turmas, setTurmas] = useState([])
  const [disciplinas, setDisciplinas] = useState([])
  const [matriculas, setMatriculas] = useState([])
  const [resumo, setResumo] = useState([])

  const [turmaId, setTurmaId] = useState('')
  const [disciplinaId, setDisciplinaId] = useState('')
  const [anoLetivo, setAnoLetivo] = useState(2026)
  const [mes, setMes] = useState(new Date().getMonth() + 1)
  const [aulasDadas, setAulasDadas] = useState(20)
  const [faltasMap, setFaltasMap] = useState({})
  const [salvando, setSalvando] = useState(false)
  const [msg, setMsg] = useState({ type: '', text: '' })

  useEffect(() => {
    api.get('/api/turmas').then((r) => {
      setTurmas(r.data)
      if (r.data.length) {
        setTurmaId(r.data[0].id)
        setAnoLetivo(r.data[0].ano_letivo || 2026)
      }
    })
    api.get('/api/disciplinas').then((r) => setDisciplinas(r.data))
  }, [])

  const turmaSelecionada = turmas.find((t) => Number(t.id) === Number(turmaId))
  const disciplinasTurma = disciplinas.filter(
    (d) =>
      turmaSelecionada &&
      d.curso_id === turmaSelecionada.curso_id &&
      d.serie_id === turmaSelecionada.serie_id
  )

  useEffect(() => {
    if (disciplinasTurma.length && !disciplinasTurma.some((d) => Number(d.id) === Number(disciplinaId))) {
      setDisciplinaId(disciplinasTurma[0].id)
    }
  }, [turmaId, disciplinas])

  const carregar = async () => {
    if (!turmaId) return
    const [resMats, resResumo] = await Promise.all([
      api.get('/api/matriculas', { params: { turma_id: turmaId } }),
      api.get('/api/frequencia/resumo', {
        params: {
          turma_id: turmaId,
          ano_letivo: anoLetivo,
          ...(disciplinaId ? { disciplina_id: disciplinaId } : {}),
        },
      }),
    ])
    const matsOrdenadas = [...resMats.data].sort((a, b) =>
      (a.aluno_nome || '').localeCompare(b.aluno_nome || '', 'pt-BR')
    )
    setMatriculas(matsOrdenadas)
    setResumo(resResumo.data)

    const baseFaltas = {}
    matsOrdenadas.forEach((m) => {
      baseFaltas[m.id] = 0
    })

    if (disciplinaId) {
      const resMensal = await api.get('/api/frequencia/mensal', {
        params: {
          turma_id: turmaId,
          disciplina_id: disciplinaId,
          ano_letivo: anoLetivo,
          mes,
        },
      })
      if (resMensal.data.length > 0) {
        setAulasDadas(resMensal.data[0].aulas_dadas)
        resMensal.data.forEach((item) => {
          baseFaltas[item.matricula_id] = item.faltas
        })
      }
    }
    setFaltasMap(baseFaltas)
  }

  useEffect(() => {
    carregar()
  }, [turmaId, disciplinaId, anoLetivo, mes])

  const salvarConsolidadoMensal = async (e) => {
    e.preventDefault()
    if (!disciplinaId) {
      setMsg({ type: 'warning', text: 'Selecione uma disciplina para lançar a frequência.' })
      return
    }
    const qtdAulas = Number(aulasDadas)
    if (!qtdAulas || qtdAulas <= 0) {
      setMsg({ type: 'warning', text: 'Informe uma quantidade válida de aulas dadas no mês.' })
      return
    }

    setSalvando(true)
    setMsg({ type: '', text: '' })
    try {
      await api.post('/api/frequencia/mensal', {
        turma_id: Number(turmaId),
        disciplina_id: Number(disciplinaId),
        ano_letivo: Number(anoLetivo),
        mes: Number(mes),
        aulas_dadas: qtdAulas,
        registros: matriculas.map((m) => ({
          matricula_id: m.id,
          faltas: Math.max(0, Number(faltasMap[m.id] || 0)),
        })),
      })
      const mesNome = MESES.find((x) => x.value === Number(mes))?.label || mes
      setMsg({
        type: 'success',
        text: `Frequência consolidada de ${mesNome}/${anoLetivo} salva e somada ao resumo anual!`,
      })
      await carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar frequência mensal.' })
    } finally {
      setSalvando(false)
    }
  }

  const mesAtualNome = MESES.find((x) => x.value === Number(mes))?.label || ''

  return (
    <Box>
      <PageHeader
        title="Controle de Frequência Mensal"
        subtitle="Módulo 10 — Lançamento consolidado de faltas por mês e soma anual (frequência mínima: 75%)"
      />

      {msg.text && (
        <Alert severity={msg.type} onClose={() => setMsg({ type: '', text: '' })} sx={{ mb: 2 }}>
          {msg.text}
        </Alert>
      )}

      <Grid container spacing={3}>
        {hasPermission('frequencia', 'lancar') && (
          <Grid item xs={12} lg={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Lançamento Consolidado Mensal
                </Typography>
                <Box component="form" onSubmit={salvarConsolidadoMensal}>
                  <Grid container spacing={2} sx={{ mb: 2 }}>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        select
                        size="small"
                        label="Turma"
                        value={turmaId}
                        onChange={(e) => {
                          const newId = e.target.value
                          setTurmaId(newId)
                          setDisciplinaId('')
                          const tSel = turmas.find((t) => Number(t.id) === Number(newId))
                          if (tSel?.ano_letivo) setAnoLetivo(tSel.ano_letivo)
                        }}
                        fullWidth
                      >
                        {turmas.map((t) => (
                          <MenuItem key={t.id} value={t.id}>
                            {t.nome}
                          </MenuItem>
                        ))}
                      </TextField>
                    </Grid>
                    <Grid item xs={12} sm={6}>
                      <TextField
                        select
                        size="small"
                        label="Disciplina"
                        value={disciplinaId}
                        onChange={(e) => setDisciplinaId(e.target.value)}
                        fullWidth
                      >
                        {disciplinasTurma.map((d) => (
                          <MenuItem key={d.id} value={d.id}>
                            {d.nome}
                          </MenuItem>
                        ))}
                      </TextField>
                    </Grid>
                    <Grid item xs={12} sm={5}>
                      <TextField
                        select
                        size="small"
                        label="Mês"
                        value={mes}
                        onChange={(e) => setMes(Number(e.target.value))}
                        fullWidth
                      >
                        {MESES.map((m) => (
                          <MenuItem key={m.value} value={m.value}>
                            {m.label}
                          </MenuItem>
                        ))}
                      </TextField>
                    </Grid>
                    <Grid item xs={6} sm={3}>
                      <TextField
                        select
                        size="small"
                        label="Ano"
                        value={anoLetivo}
                        onChange={(e) => setAnoLetivo(Number(e.target.value))}
                        fullWidth
                      >
                        {[2024, 2025, 2026, 2027, 2028].map((a) => (
                          <MenuItem key={a} value={a}>
                            {a}
                          </MenuItem>
                        ))}
                      </TextField>
                    </Grid>
                    <Grid item xs={6} sm={4}>
                      <TextField
                        size="small"
                        label="Aulas no Mês"
                        type="number"
                        inputProps={{ min: 1, max: 200 }}
                        value={aulasDadas}
                        onChange={(e) => setAulasDadas(e.target.value)}
                        fullWidth
                        required
                      />
                    </Grid>
                  </Grid>

                  <TableContainer sx={{ maxHeight: 460 }}>
                    <Table size="small" stickyHeader>
                      <TableHead>
                        <TableRow>
                          <TableCell>Matrícula</TableCell>
                          <TableCell>Aluno</TableCell>
                          <TableCell sx={{ width: 130 }}>Faltas ({mesAtualNome})</TableCell>
                          <TableCell align="right">Freq. Mês</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {matriculas.map((m) => {
                          const totalAulas = Math.max(1, Number(aulasDadas) || 1)
                          const faltas = Math.max(0, Number(faltasMap[m.id] ?? 0))
                          const presencas = Math.max(0, totalAulas - faltas)
                          const freqMes = Math.round((presencas / totalAulas) * 1000) / 10
                          return (
                            <TableRow key={m.id} hover>
                              <TableCell>{m.aluno_matricula}</TableCell>
                              <TableCell sx={{ fontWeight: 600 }}>{m.aluno_nome}</TableCell>
                              <TableCell>
                                <TextField
                                  size="small"
                                  type="number"
                                  inputProps={{ min: 0, max: totalAulas }}
                                  value={faltasMap[m.id] ?? 0}
                                  onChange={(e) => {
                                    const val = e.target.value === '' ? '' : Math.max(0, Number(e.target.value))
                                    setFaltasMap({ ...faltasMap, [m.id]: val })
                                  }}
                                  fullWidth
                                />
                              </TableCell>
                              <TableCell align="right">
                                <Chip
                                  size="small"
                                  label={`${freqMes}%`}
                                  color={freqMes >= 75 ? 'success' : 'error'}
                                  variant="outlined"
                                />
                              </TableCell>
                            </TableRow>
                          )
                        })}
                        {matriculas.length === 0 && (
                          <TableRow>
                            <TableCell colSpan={4} align="center">
                              Nenhum aluno matriculado nesta turma.
                            </TableCell>
                          </TableRow>
                        )}
                      </TableBody>
                    </Table>
                  </TableContainer>

                  <Button
                    type="submit"
                    variant="contained"
                    startIcon={<Save />}
                    sx={{ mt: 2 }}
                    fullWidth
                    disabled={matriculas.length === 0 || salvando}
                  >
                    {salvando ? 'Salvando...' : `Salvar Frequência de ${mesAtualNome}/${anoLetivo}`}
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        )}

        <Grid item xs={12} lg={hasPermission('frequencia', 'lancar') ? 6 : 12}>
          <Card>
            <CardContent>
              <Typography variant="h6" sx={{ mb: 0.5 }}>
                Resumo Consolidado ({anoLetivo})
              </Typography>
              <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 2 }}>
                Soma acumulada de todos os meses lançados no ano letivo
              </Typography>
              <TableContainer sx={{ maxHeight: 540 }}>
                <Table size="small" stickyHeader>
                  <TableHead>
                    <TableRow>
                      <TableCell>Aluno</TableCell>
                      <TableCell>Disciplina</TableCell>
                      <TableCell align="center">Meses</TableCell>
                      <TableCell align="center">Aulas</TableCell>
                      <TableCell align="center">Presenças</TableCell>
                      <TableCell align="center">Faltas</TableCell>
                      <TableCell align="center">Freq %</TableCell>
                      <TableCell>Situação</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {resumo.map((r, idx) => (
                      <TableRow key={`${r.matricula_id}-${r.disciplina_id}-${idx}`} hover>
                        <TableCell sx={{ fontWeight: 600 }}>{r.aluno_nome}</TableCell>
                        <TableCell>{r.disciplina_nome}</TableCell>
                        <TableCell align="center">{r.meses_lancados}</TableCell>
                        <TableCell align="center">{r.total_aulas}</TableCell>
                        <TableCell align="center">{r.total_presencas}</TableCell>
                        <TableCell align="center">{r.total_faltas}</TableCell>
                        <TableCell align="center" sx={{ fontWeight: 700 }}>
                          {r.percentual_frequencia}%
                        </TableCell>
                        <TableCell>
                          <Chip
                            size="small"
                            label={r.situacao_frequencia}
                            color={r.situacao_frequencia === 'Regular' ? 'success' : 'error'}
                          />
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
