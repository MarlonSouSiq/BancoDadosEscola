import React, { useEffect, useState } from 'react'
import {
  Box,
  Button,
  Card,
  CardActions,
  CardContent,
  Grid,
  MenuItem,
  TextField,
  Typography,
} from '@mui/material'
import { PictureAsPdf, TableView } from '@mui/icons-material'
import { useSearchParams } from 'react-router-dom'
import api, { downloadProtectedFile } from '../api/client'
import PageHeader from '../components/PageHeader'

const RELATORIOS = [
  { key: 'alunos_por_turma', title: 'Alunos por Turma', desc: 'Listagem completa de alunos matriculados por turma.' },
  { key: 'boletim', title: 'Boletim Escolar', desc: 'Notas bimestrais, recuperações, nota final e frequência.' },
  { key: 'historico', title: 'Histórico Escolar', desc: 'Trajetória acadêmica de séries, turmas e resultados.' },
  { key: 'frequencia', title: 'Frequência', desc: 'Total de presenças, faltas e verificação do limite de 75%.' },
  { key: 'pagamentos', title: 'Pagamentos', desc: 'Mensalidades quitadas e em aberto por aluno e ano.' },
  { key: 'inadimplencia', title: 'Inadimplência', desc: 'Relação de parcelas vencidas com dias em atraso.' },
  { key: 'professores', title: 'Professores', desc: 'Corpo docente, formação e especialidades.' },
  { key: 'disciplinas', title: 'Disciplinas', desc: 'Grade curricular de disciplinas técnicas e núcleo comum.' },
  { key: 'cursos', title: 'Cursos', desc: 'Catálogo de cursos técnicos, duração, turno e carga horária.' },
]

export default function RelatoriosPage() {
  const [searchParams] = useSearchParams()
  const tipoQuery = searchParams.get('tipo')
  const [turmas, setTurmas] = useState([])
  const [alunos, setAlunos] = useState([])
  const [turmaId, setTurmaId] = useState('')
  const [alunoId, setAlunoId] = useState('')
  const [anoLetivo, setAnoLetivo] = useState(2026)

  useEffect(() => {
    api.get('/api/turmas').then((r) => setTurmas(r.data))
    api.get('/api/alunos').then((r) => setAlunos(r.data))
  }, [])

  const baixar = (tipo, formato) => {
    const params = new URLSearchParams()
    if (turmaId) params.set('turma_id', turmaId)
    if (alunoId) params.set('aluno_id', alunoId)
    if (anoLetivo) params.set('ano_letivo', anoLetivo)
    const ext = formato === 'pdf' ? 'pdf' : 'xlsx'
    downloadProtectedFile(`/api/relatorios/${tipo}/${formato}?${params.toString()}`, `relatorio_${tipo}.${ext}`)
  }

  return (
    <Box>
      <PageHeader
        title="Central de Relatórios (PDF e Excel)"
        subtitle="Módulo 13 — Geração e exportação automática para C:\\BancoDeDadosEscola\\relatorios"
      />

      <Card sx={{ p: 2, mb: 3 }}>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={4}>
            <TextField select size="small" label="Filtrar por Turma (opcional)" value={turmaId} onChange={(e) => setTurmaId(e.target.value)} fullWidth>
              <MenuItem value="">Todas as Turmas</MenuItem>
              {turmas.map((t) => <MenuItem key={t.id} value={t.id}>{t.nome}</MenuItem>)}
            </TextField>
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField select size="small" label="Filtrar por Aluno (opcional)" value={alunoId} onChange={(e) => setAlunoId(e.target.value)} fullWidth>
              <MenuItem value="">Todos os Alunos</MenuItem>
              {alunos.map((a) => <MenuItem key={a.id} value={a.id}>{a.matricula} — {a.nome_completo}</MenuItem>)}
            </TextField>
          </Grid>
          <Grid item xs={12} sm={4}>
            <TextField size="small" label="Ano Letivo" type="number" value={anoLetivo} onChange={(e) => setAnoLetivo(e.target.value)} fullWidth />
          </Grid>
        </Grid>
      </Card>

      <Grid container spacing={2.5}>
        {RELATORIOS.map((rel) => {
          const highlight = tipoQuery === rel.key
          return (
            <Grid item xs={12} sm={6} md={4} key={rel.key}>
              <Card
                sx={{
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  borderColor: highlight ? 'primary.main' : undefined,
                  borderWidth: highlight ? 2 : 1,
                }}
              >
                <CardContent sx={{ flexGrow: 1 }}>
                  <Typography variant="h6" color="primary.dark">
                    {rel.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    {rel.desc}
                  </Typography>
                </CardContent>
                <CardActions sx={{ px: 2, pb: 2, gap: 1 }}>
                  <Button
                    variant="contained"
                    color="error"
                    size="small"
                    startIcon={<PictureAsPdf />}
                    onClick={() => baixar(rel.key, 'pdf')}
                  >
                    PDF
                  </Button>
                  <Button
                    variant="contained"
                    color="success"
                    size="small"
                    startIcon={<TableView />}
                    onClick={() => baixar(rel.key, 'excel')}
                  >
                    Excel
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          )
        })}
      </Grid>
    </Box>
  )
}
