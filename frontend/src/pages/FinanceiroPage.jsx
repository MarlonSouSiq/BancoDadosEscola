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
import { Add, Clear, Payments } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

const REFERENCIAS_OPCOES = [
  'Matrícula',
  'Janeiro',
  'Fevereiro',
  'Março',
  'Abril',
  'Maio',
  'Junho',
  'Julho',
  'Agosto',
  'Setembro',
  'Outubro',
  'Novembro',
  'Dezembro',
]

const FORMAS_PAGAMENTO = [
  'PIX',
  'Boleto',
  'Cartão de Crédito',
  'Cartão de Débito',
  'Dinheiro',
  'Transferência',
]

const ANOS_OPCOES = [2024, 2025, 2026, 2027, 2028]

export default function FinanceiroPage({ filtroInicial = 'todos' }) {
  const { hasPermission } = useAuth()
  const [mensalidades, setMensalidades] = useState([])
  const [alunos, setAlunos] = useState([])
  const [alunoFiltro, setAlunoFiltro] = useState('')
  const [anoFiltro, setAnoFiltro] = useState('')
  const [referenciaFiltro, setReferenciaFiltro] = useState('')
  const [formaFiltro, setFormaFiltro] = useState('')
  const [situacaoFiltro, setSituacaoFiltro] = useState(
    filtroInicial === 'inadimplencia' ? 'Atrasado' : ''
  )
  const [openCarne, setOpenCarne] = useState(false)
  const [payModal, setPayModal] = useState(null)

  const [carneForm, setCarneForm] = useState({
    aluno_id: '',
    ano_referencia: 2026,
    valor_matricula: 450,
    valor_mensalidade: 450,
    dia_vencimento: 10,
    incluir_matricula: true,
    mes_inicio: 1,
    mes_fim: 12,
  })
  const [payForm, setPayForm] = useState({
    data_pagamento: new Date().toISOString().slice(0, 10),
    forma_pagamento: 'PIX',
    valor_pago: '',
  })
  const [msg, setMsg] = useState({ type: '', text: '' })

  useEffect(() => {
    setSituacaoFiltro(filtroInicial === 'inadimplencia' ? 'Atrasado' : '')
    if (filtroInicial === 'inadimplencia') {
      setFormaFiltro('')
    }
  }, [filtroInicial])

  useEffect(() => {
    api.get('/api/alunos').then((r) => setAlunos(r.data))
  }, [])

  const carregar = () => {
    const endpoint =
      filtroInicial === 'inadimplencia' ? '/api/financeiro/inadimplencia' : '/api/financeiro/mensalidades'
    const params = {}
    if (alunoFiltro) params.aluno_id = Number(alunoFiltro)
    if (anoFiltro) params.ano_referencia = Number(anoFiltro)
    if (referenciaFiltro) params.referencia = referenciaFiltro
    if (filtroInicial !== 'inadimplencia') {
      if (situacaoFiltro) params.situacao = situacaoFiltro
      if (formaFiltro) params.forma_pagamento = formaFiltro
    }
    api.get(endpoint, { params }).then((r) => setMensalidades(r.data))
  }

  useEffect(() => {
    carregar()
  }, [alunoFiltro, anoFiltro, referenciaFiltro, formaFiltro, situacaoFiltro, filtroInicial])

  const limparFiltros = () => {
    setAlunoFiltro('')
    setAnoFiltro('')
    setReferenciaFiltro('')
    setFormaFiltro('')
    setSituacaoFiltro(filtroInicial === 'inadimplencia' ? 'Atrasado' : '')
  }

  const gerarCarne = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/financeiro/carne', {
        ...carneForm,
        aluno_id: Number(carneForm.aluno_id),
        ano_referencia: Number(carneForm.ano_referencia),
        valor_matricula: Number(carneForm.valor_matricula),
        valor_mensalidade: Number(carneForm.valor_mensalidade),
        dia_vencimento: Number(carneForm.dia_vencimento),
        mes_inicio: Number(carneForm.mes_inicio),
        mes_fim: Number(carneForm.mes_fim),
      })
      setMsg({ type: 'success', text: 'Carnê anual gerado com sucesso!' })
      setOpenCarne(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao gerar carnê.' })
    }
  }

  const registrarPagamento = async (e) => {
    e.preventDefault()
    try {
      await api.post(`/api/financeiro/mensalidades/${payModal.id}/pagar`, {
        data_pagamento: payForm.data_pagamento,
        forma_pagamento: payForm.forma_pagamento,
        valor_pago: payForm.valor_pago ? Number(payForm.valor_pago) : null,
      })
      setMsg({ type: 'success', text: 'Recebimento registrado com sucesso!' })
      setPayModal(null)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao registrar pagamento.' })
    }
  }

  const cancelar = async (id) => {
    if (!window.confirm('Cancelar esta mensalidade?')) return
    await api.post(`/api/financeiro/mensalidades/${id}/cancelar`)
    carregar()
  }

  const money = (v) => Number(v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

  return (
    <Box>
      <PageHeader
        title={
          filtroInicial === 'inadimplencia'
            ? 'Controle de Inadimplência'
            : filtroInicial === 'recebimentos'
            ? 'Recebimentos Escolares'
            : 'Mensalidades e Financeiro'
        }
        subtitle="Módulo 11 — Matrícula e mensalidades (Janeiro a Dezembro), baixas e inadimplência"
        actions={
          hasPermission('financeiro', 'criar') && (
            <Button variant="contained" startIcon={<Add />} onClick={() => setOpenCarne(true)}>
              Gerar Carnê Anual
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={1.5} alignItems="center">
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              select
              size="small"
              label="Aluno"
              value={alunoFiltro}
              onChange={(e) => setAlunoFiltro(e.target.value)}
              fullWidth
            >
              <MenuItem value="">Todos os Alunos</MenuItem>
              {alunos.map((a) => (
                <MenuItem key={a.id} value={a.id}>
                  {a.matricula} — {a.nome_completo}
                </MenuItem>
              ))}
            </TextField>
          </Grid>
          <Grid item xs={6} sm={3} md={1.5}>
            <TextField
              select
              size="small"
              label="Ano"
              value={anoFiltro}
              onChange={(e) => setAnoFiltro(e.target.value)}
              fullWidth
            >
              <MenuItem value="">Todos</MenuItem>
              {ANOS_OPCOES.map((ano) => (
                <MenuItem key={ano} value={ano}>{ano}</MenuItem>
              ))}
            </TextField>
          </Grid>
          <Grid item xs={6} sm={3} md={2}>
            <TextField
              select
              size="small"
              label="Referência"
              value={referenciaFiltro}
              onChange={(e) => setReferenciaFiltro(e.target.value)}
              fullWidth
            >
              <MenuItem value="">Todas</MenuItem>
              {REFERENCIAS_OPCOES.map((ref) => (
                <MenuItem key={ref} value={ref}>{ref}</MenuItem>
              ))}
            </TextField>
          </Grid>
          {filtroInicial !== 'inadimplencia' && (
            <>
              <Grid item xs={6} sm={4} md={2}>
                <TextField
                  select
                  size="small"
                  label="Forma Pagamento"
                  value={formaFiltro}
                  onChange={(e) => setFormaFiltro(e.target.value)}
                  fullWidth
                >
                  <MenuItem value="">Todas</MenuItem>
                  {FORMAS_PAGAMENTO.map((f) => (
                    <MenuItem key={f} value={f}>{f}</MenuItem>
                  ))}
                </TextField>
              </Grid>
              <Grid item xs={6} sm={4} md={2}>
                <TextField
                  select
                  size="small"
                  label="Situação"
                  value={situacaoFiltro}
                  onChange={(e) => setSituacaoFiltro(e.target.value)}
                  fullWidth
                >
                  <MenuItem value="">Todas</MenuItem>
                  <MenuItem value="Aberto">Aberto</MenuItem>
                  <MenuItem value="Atrasado">Atrasado</MenuItem>
                  <MenuItem value="Pago">Pago</MenuItem>
                  <MenuItem value="Cancelado">Cancelado</MenuItem>
                </TextField>
              </Grid>
            </>
          )}
          <Grid item xs={12} sm={4} md={1.5}>
            <Button
              variant="outlined"
              size="small"
              startIcon={<Clear />}
              onClick={limparFiltros}
              fullWidth
              sx={{ height: 40 }}
            >
              Limpar
            </Button>
          </Grid>
        </Grid>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Matrícula</TableCell>
                <TableCell>Aluno</TableCell>
                <TableCell>Ano</TableCell>
                <TableCell>Referência</TableCell>
                <TableCell>Valor</TableCell>
                <TableCell>Vencimento</TableCell>
                <TableCell>Pagamento</TableCell>
                <TableCell>Forma</TableCell>
                <TableCell>Situação</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {mensalidades.map((m) => (
                <TableRow key={m.id} hover>
                  <TableCell>{m.aluno_matricula}</TableCell>
                  <TableCell sx={{ fontWeight: 600 }}>{m.aluno_nome}</TableCell>
                  <TableCell>{m.ano_referencia}</TableCell>
                  <TableCell>{m.referencia}</TableCell>
                  <TableCell>{money(m.valor)}</TableCell>
                  <TableCell>{new Date(m.vencimento + 'T00:00:00').toLocaleDateString('pt-BR')}</TableCell>
                  <TableCell>{m.data_pagamento ? new Date(m.data_pagamento + 'T00:00:00').toLocaleDateString('pt-BR') : '-'}</TableCell>
                  <TableCell>{m.forma_pagamento || '-'}</TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={m.situacao}
                      color={
                        m.situacao === 'Pago'
                          ? 'success'
                          : m.situacao === 'Atrasado'
                          ? 'error'
                          : m.situacao === 'Aberto'
                          ? 'primary'
                          : 'default'
                      }
                    />
                  </TableCell>
                  <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                    {hasPermission('financeiro', 'receber') && (m.situacao === 'Aberto' || m.situacao === 'Atrasado') && (
                      <Button
                        size="small"
                        color="success"
                        startIcon={<Payments />}
                        onClick={() => {
                          setPayModal(m)
                          setPayForm({ ...payForm, valor_pago: m.valor })
                        }}
                      >
                        Receber
                      </Button>
                    )}
                    {hasPermission('financeiro', 'cancelar') && m.situacao !== 'Pago' && m.situacao !== 'Cancelado' && (
                      <Button size="small" color="error" onClick={() => cancelar(m.id)}>
                        Cancelar
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Dialog open={openCarne} onClose={() => setOpenCarne(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Gerar Carnê de Mensalidades</DialogTitle>
        <Box component="form" onSubmit={gerarCarne}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField select label="Aluno" value={carneForm.aluno_id} onChange={(e) => setCarneForm({ ...carneForm, aluno_id: e.target.value })} fullWidth required>
                  {alunos.map((a) => <MenuItem key={a.id} value={a.id}>{a.matricula} — {a.nome_completo}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField label="Ano" type="number" value={carneForm.ano_referencia} onChange={(e) => setCarneForm({ ...carneForm, ano_referencia: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField label="Valor Matrícula" type="number" value={carneForm.valor_matricula} onChange={(e) => setCarneForm({ ...carneForm, valor_matricula: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={6} sm={4}>
                <TextField label="Valor Mensalidade" type="number" value={carneForm.valor_mensalidade} onChange={(e) => setCarneForm({ ...carneForm, valor_mensalidade: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={4}>
                <TextField label="Dia Venc." type="number" value={carneForm.dia_vencimento} onChange={(e) => setCarneForm({ ...carneForm, dia_vencimento: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={4}>
                <TextField label="Mês Início" type="number" value={carneForm.mes_inicio} onChange={(e) => setCarneForm({ ...carneForm, mes_inicio: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={4}>
                <TextField label="Mês Fim" type="number" value={carneForm.mes_fim} onChange={(e) => setCarneForm({ ...carneForm, mes_fim: e.target.value })} fullWidth required />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenCarne(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Gerar Parcelas</Button>
          </DialogActions>
        </Box>
      </Dialog>

      <Dialog open={Boolean(payModal)} onClose={() => setPayModal(null)} maxWidth="xs" fullWidth>
        <DialogTitle>Receber Parcela — {payModal?.referencia}</DialogTitle>
        <Box component="form" onSubmit={registrarPagamento}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField label="Data do Pagamento" type="date" InputLabelProps={{ shrink: true }} value={payForm.data_pagamento} onChange={(e) => setPayForm({ ...payForm, data_pagamento: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={12}>
                <TextField select label="Forma de Pagamento" value={payForm.forma_pagamento} onChange={(e) => setPayForm({ ...payForm, forma_pagamento: e.target.value })} fullWidth required>
                  {['PIX', 'Boleto', 'Cartão de Crédito', 'Cartão de Débito', 'Dinheiro', 'Transferência'].map((f) => (
                    <MenuItem key={f} value={f}>{f}</MenuItem>
                  ))}
                </TextField>
              </Grid>
              <Grid item xs={12}>
                <TextField label="Valor Pago (R$)" type="number" inputProps={{ step: '0.01' }} value={payForm.valor_pago} onChange={(e) => setPayForm({ ...payForm, valor_pago: e.target.value })} fullWidth required />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setPayModal(null)}>Cancelar</Button>
            <Button type="submit" variant="contained" color="success">Confirmar Recebimento</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
