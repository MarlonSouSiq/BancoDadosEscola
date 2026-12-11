import React, { useEffect, useState } from 'react'
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  Grid,
  MenuItem,
  TextField,
  Typography,
} from '@mui/material'
import { Add, ExpandMore, History } from '@mui/icons-material'
import api from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

export default function ConteudosPage() {
  const { hasPermission } = useAuth()
  const [conteudos, setConteudos] = useState([])
  const [disciplinas, setDisciplinas] = useState([])
  const [open, setOpen] = useState(false)
  const [editItem, setEditItem] = useState(null)
  const [form, setForm] = useState({
    disciplina_id: '',
    ano_letivo: 2026,
    conteudo_programatico: '',
    objetivos: '',
    competencias: '',
    habilidades: '',
    justificativa_alteracao: '',
  })
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api.get('/api/conteudos').then((r) => setConteudos(r.data))
    api.get('/api/disciplinas').then((r) => setDisciplinas(r.data))
  }

  useEffect(() => {
    carregar()
  }, [])

  const salvar = async (e) => {
    e.preventDefault()
    try {
      if (editItem) {
        await api.put(`/api/conteudos/${editItem.id}`, form)
        setMsg({ type: 'success', text: 'Nova versão publicada preservando o histórico!' })
      } else {
        await api.post('/api/conteudos', {
          ...form,
          disciplina_id: Number(form.disciplina_id),
          ano_letivo: Number(form.ano_letivo),
        })
        setMsg({ type: 'success', text: 'Conteúdo programático salvo!' })
      }
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar conteúdo.' })
    }
  }

  return (
    <Box>
      <PageHeader
        title="Conteúdo Programático e Versionamento"
        subtitle="Módulo 7 — Planos de ensino, objetivos, competências, habilidades e histórico de versões"
        actions={
          hasPermission('conteudos', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setEditItem(null)
                setForm({
                  disciplina_id: disciplinas[0]?.id || '',
                  ano_letivo: 2026,
                  conteudo_programatico: '',
                  objetivos: '',
                  competencias: '',
                  habilidades: '',
                  justificativa_alteracao: '',
                })
                setOpen(true)
              }}
            >
              Inserir Conteúdo
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Grid container spacing={2}>
        {conteudos.map((c) => {
          const atual = c.versoes[0]
          return (
            <Grid item xs={12} key={c.id}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1 }}>
                    <Box>
                      <Typography variant="h6">
                        {c.disciplina_nome} — {c.ano_letivo}
                      </Typography>
                      <Chip
                        size="small"
                        color="primary"
                        icon={<History fontSize="small" />}
                        label={`Versão Atual: v${c.versao_atual}`}
                        sx={{ mt: 0.5 }}
                      />
                    </Box>
                    {hasPermission('conteudos', 'editar') && atual && (
                      <Button
                        variant="outlined"
                        onClick={() => {
                          setEditItem(c)
                          setForm({
                            disciplina_id: c.disciplina_id,
                            ano_letivo: c.ano_letivo,
                            conteudo_programatico: atual.conteudo_programatico,
                            objetivos: atual.objetivos,
                            competencias: atual.competencias,
                            habilidades: atual.habilidades,
                            justificativa_alteracao: '',
                          })
                          setOpen(true)
                        }}
                      >
                        Editar / Nova Versão
                      </Button>
                    )}
                  </Box>

                  {atual && (
                    <Grid container spacing={2} sx={{ mt: 1 }}>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="primary.dark">Conteúdo Programático</Typography>
                        <Typography variant="body2">{atual.conteudo_programatico}</Typography>
                      </Grid>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="primary.dark">Objetivos</Typography>
                        <Typography variant="body2">{atual.objetivos}</Typography>
                      </Grid>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="primary.dark">Competências</Typography>
                        <Typography variant="body2">{atual.competencias}</Typography>
                      </Grid>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="primary.dark">Habilidades</Typography>
                        <Typography variant="body2">{atual.habilidades}</Typography>
                      </Grid>
                    </Grid>
                  )}

                  <Divider sx={{ my: 2 }} />
                  <Accordion elevation={0} sx={{ bgcolor: '#333b47', border: '1px solid #545e6e' }}>
                    <AccordionSummary expandIcon={<ExpandMore />}>
                      <Typography variant="body2" fontWeight={600}>
                        Histórico de Versões ({c.versoes.length})
                      </Typography>
                    </AccordionSummary>
                    <AccordionDetails>
                      {c.versoes.map((v) => (
                        <Box key={v.id} sx={{ mb: 1.5, p: 1.5, bgcolor: '#313843', borderRadius: 1, border: '1px solid #545e6e' }}>
                          <Typography variant="caption" fontWeight={700} color="primary">
                            v{v.versao} — {new Date(v.created_at).toLocaleString('pt-BR')} — {v.justificativa_alteracao || 'Sem observação'}
                          </Typography>
                          <Typography variant="body2" sx={{ mt: 0.5 }}>{v.conteudo_programatico}</Typography>
                        </Box>
                      ))}
                    </AccordionDetails>
                  </Accordion>
                </CardContent>
              </Card>
            </Grid>
          )
        })}
      </Grid>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>{editItem ? `Nova Versão — ${editItem.disciplina_nome}` : 'Novo Conteúdo Programático'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Grid container spacing={2}>
              {!editItem && (
                <>
                  <Grid item xs={12} sm={8}>
                    <TextField
                      select
                      label="Disciplina"
                      value={form.disciplina_id}
                      onChange={(e) => setForm({ ...form, disciplina_id: e.target.value })}
                      fullWidth
                      required
                    >
                      {disciplinas.map((d) => <MenuItem key={d.id} value={d.id}>{d.sigla} — {d.nome}</MenuItem>)}
                    </TextField>
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField
                      label="Ano Letivo"
                      type="number"
                      value={form.ano_letivo}
                      onChange={(e) => setForm({ ...form, ano_letivo: e.target.value })}
                      fullWidth
                      required
                    />
                  </Grid>
                </>
              )}
              <Grid item xs={12}>
                <TextField
                  label="Conteúdo Programático"
                  value={form.conteudo_programatico}
                  onChange={(e) => setForm({ ...form, conteudo_programatico: e.target.value })}
                  fullWidth
                  multiline
                  rows={3}
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Objetivos"
                  value={form.objetivos}
                  onChange={(e) => setForm({ ...form, objetivos: e.target.value })}
                  fullWidth
                  multiline
                  rows={2}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="Competências"
                  value={form.competencias}
                  onChange={(e) => setForm({ ...form, competencias: e.target.value })}
                  fullWidth
                  multiline
                  rows={2}
                  required
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  label="Habilidades"
                  value={form.habilidades}
                  onChange={(e) => setForm({ ...form, habilidades: e.target.value })}
                  fullWidth
                  multiline
                  rows={2}
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  label="Justificativa da Versão / Alteração"
                  value={form.justificativa_alteracao}
                  onChange={(e) => setForm({ ...form, justificativa_alteracao: e.target.value })}
                  fullWidth
                />
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpen(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Salvar Versão</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
