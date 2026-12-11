import React, { useEffect, useState } from 'react'
import {
  Alert,
  Avatar,
  Box,
  Button,
  Card,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  Grid,
  IconButton,
  MenuItem,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tabs,
  TextField,
  Typography,
} from '@mui/material'
import { Add, CloudUpload, Delete, Download, Edit, FolderOpen } from '@mui/icons-material'
import api, { downloadProtectedFile } from '../api/client'
import PageHeader from '../components/PageHeader'
import { useAuth } from '../context/AuthContext'

const EMPTY_ALUNO = {
  nome_completo: '',
  nome_social: '',
  cpf: '',
  rg: '',
  sexo: 'Não informado',
  data_nascimento: '2009-01-01',
  telefone: '',
  whatsapp: '',
  email: '',
  turma_ingresso_id: '',
  status: 'Matriculado',
  endereco: { cep: '', logradouro: '', numero: '', complemento: '', bairro: '', cidade: '', estado: '' },
  pai: { nome: '', telefone: '', cpf: '' },
  mae: { nome: '', telefone: '', cpf: '' },
  financeiro: { nome: '', telefone: '', cpf: '' },
}

export default function AlunosPage() {
  const { hasPermission } = useAuth()
  const [alunos, setAlunos] = useState([])
  const [turmas, setTurmas] = useState([])
  const [busca, setBusca] = useState('')
  const [open, setOpen] = useState(false)
  const [tab, setTab] = useState(0)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState(EMPTY_ALUNO)
  const [docsModalAluno, setDocsModalAluno] = useState(null)
  const [tipoDoc, setTipoDoc] = useState('RG / CPF')
  const [arquivoDoc, setArquivoDoc] = useState(null)
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api.get('/api/alunos', { params: busca ? { busca } : {} }).then((r) => setAlunos(r.data))
    api.get('/api/turmas').then((r) => setTurmas(r.data))
  }

  useEffect(() => {
    carregar()
  }, [])

  const abrirEdicao = (a) => {
    const getResp = (tipo) => a.responsaveis?.find((r) => r.tipo_vinculo === tipo) || { nome: '', telefone: '', cpf: '' }
    setEditId(a.id)
    setTab(0)
    setForm({
      nome_completo: a.nome_completo,
      nome_social: a.nome_social || '',
      cpf: a.cpf,
      rg: a.rg || '',
      sexo: a.sexo || 'Não informado',
      data_nascimento: a.data_nascimento,
      telefone: a.telefone || '',
      whatsapp: a.whatsapp || '',
      email: a.email || '',
      turma_ingresso_id: a.turma_ingresso_id || '',
      status: a.status,
      endereco: a.endereco || { cep: '', logradouro: '', numero: '', complemento: '', bairro: '', cidade: '', estado: '' },
      pai: getResp('Pai'),
      mae: getResp('Mãe'),
      financeiro: getResp('Responsável Financeiro'),
    })
    setOpen(true)
  }

  const salvar = async (e) => {
    e.preventDefault()
    const responsaveis = []
    if (form.pai.nome) responsaveis.push({ tipo_vinculo: 'Pai', ...form.pai })
    if (form.mae.nome) responsaveis.push({ tipo_vinculo: 'Mãe', ...form.mae })
    if (form.financeiro.nome) responsaveis.push({ tipo_vinculo: 'Responsável Financeiro', ...form.financeiro })

    const payload = {
      nome_completo: form.nome_completo,
      nome_social: form.nome_social || null,
      cpf: form.cpf,
      rg: form.rg || null,
      sexo: form.sexo,
      data_nascimento: form.data_nascimento,
      telefone: form.telefone || null,
      whatsapp: form.whatsapp || null,
      email: form.email || null,
      turma_ingresso_id: form.turma_ingresso_id ? Number(form.turma_ingresso_id) : null,
      status: form.status,
      endereco: form.endereco,
      responsaveis,
    }

    try {
      if (editId) {
        await api.put(`/api/alunos/${editId}`, payload)
      } else {
        await api.post('/api/alunos', payload)
      }
      setMsg({ type: 'success', text: 'Cadastro do aluno salvo com sucesso!' })
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar aluno.' })
    }
  }

  const enviarFoto = async (alunoId, file) => {
    if (!file) return
    const fd = new FormData()
    fd.append('arquivo', file)
    await api.post(`/api/alunos/${alunoId}/foto`, fd)
    carregar()
    if (docsModalAluno?.id === alunoId) {
      const r = await api.get(`/api/alunos/${alunoId}`)
      setDocsModalAluno(r.data)
    }
  }

  const enviarDocumento = async (e) => {
    e.preventDefault()
    if (!arquivoDoc || !docsModalAluno) return
    const fd = new FormData()
    fd.append('tipo_documento', tipoDoc)
    fd.append('arquivo', arquivoDoc)
    await api.post(`/api/alunos/${docsModalAluno.id}/documentos`, fd)
    setArquivoDoc(null)
    const r = await api.get(`/api/alunos/${docsModalAluno.id}`)
    setDocsModalAluno(r.data)
    carregar()
  }

  return (
    <Box>
      <PageHeader
        title="Cadastro Completo de Alunos"
        subtitle="Módulo 4 — Dados pessoais, endereço, responsáveis, matrícula automática e documentos"
        actions={
          hasPermission('alunos', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setEditId(null)
                setTab(0)
                setForm(EMPTY_ALUNO)
                setOpen(true)
              }}
            >
              Novo Aluno
            </Button>
          )
        }
      />

      {msg.text && <Alert severity={msg.type} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Card sx={{ p: 2, mb: 2 }}>
        <Box sx={{ display: 'flex', gap: 1.5, flexWrap: 'wrap' }}>
          <TextField
            size="small"
            label="Buscar por nome, matrícula ou CPF"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            sx={{ minWidth: 260, flexGrow: 1 }}
          />
          <Button variant="outlined" onClick={carregar}>Pesquisar</Button>
        </Box>
      </Card>

      <Card>
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Foto</TableCell>
                <TableCell>Matrícula</TableCell>
                <TableCell>Nome Completo</TableCell>
                <TableCell>CPF</TableCell>
                <TableCell>Telefone / WhatsApp</TableCell>
                <TableCell>Turma Ingresso</TableCell>
                <TableCell>Status</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {alunos.map((a) => (
                <TableRow key={a.id} hover>
                  <TableCell>
                    <Avatar src={a.foto_path || undefined} sx={{ width: 32, height: 32 }}>
                      {a.nome_completo.charAt(0)}
                    </Avatar>
                  </TableCell>
                  <TableCell sx={{ fontWeight: 700 }}>{a.matricula}</TableCell>
                  <TableCell>{a.nome_completo}</TableCell>
                  <TableCell>{a.cpf}</TableCell>
                  <TableCell>{a.whatsapp || a.telefone || '-'}</TableCell>
                  <TableCell>{a.turma_ingresso_nome || '-'}</TableCell>
                  <TableCell>
                    <Chip
                      size="small"
                      label={a.status}
                      color={a.status === 'Matriculado' ? 'primary' : a.status === 'Formado' ? 'success' : 'warning'}
                    />
                  </TableCell>
                  <TableCell align="right">
                    <IconButton size="small" color="secondary" title="Foto e Documentos" onClick={() => setDocsModalAluno(a)}>
                      <FolderOpen fontSize="small" />
                    </IconButton>
                    {hasPermission('alunos', 'editar') && (
                      <IconButton size="small" color="primary" onClick={() => abrirEdicao(a)}>
                        <Edit fontSize="small" />
                      </IconButton>
                    )}
                    {hasPermission('alunos', 'excluir') && (
                      <IconButton
                        size="small"
                        color="error"
                        onClick={async () => {
                          if (window.confirm('Excluir aluno?')) {
                            await api.delete(`/api/alunos/${a.id}`)
                            carregar()
                          }
                        }}
                      >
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

      {/* Modal Cadastro Completo */}
      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>{editId ? 'Editar Aluno' : 'Cadastrar Novo Aluno'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2, borderBottom: 1, borderColor: 'divider' }}>
              <Tab label="Dados Pessoais & Acadêmico" />
              <Tab label="Contatos & Endereço" />
              <Tab label="Responsáveis" />
            </Tabs>

            {tab === 0 && (
              <Grid container spacing={2}>
                <Grid item xs={12} sm={8}>
                  <TextField label="Nome Completo" value={form.nome_completo} onChange={(e) => setForm({ ...form, nome_completo: e.target.value })} fullWidth required />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField label="Nome Social" value={form.nome_social} onChange={(e) => setForm({ ...form, nome_social: e.target.value })} fullWidth />
                </Grid>
                <Grid item xs={6} sm={4}>
                  <TextField label="CPF" value={form.cpf} onChange={(e) => setForm({ ...form, cpf: e.target.value })} fullWidth required />
                </Grid>
                <Grid item xs={6} sm={4}>
                  <TextField label="RG" value={form.rg} onChange={(e) => setForm({ ...form, rg: e.target.value })} fullWidth />
                </Grid>
                <Grid item xs={6} sm={4}>
                  <TextField label="Data de Nascimento" type="date" InputLabelProps={{ shrink: true }} value={form.data_nascimento} onChange={(e) => setForm({ ...form, data_nascimento: e.target.value })} fullWidth required />
                </Grid>
                <Grid item xs={6} sm={4}>
                  <TextField select label="Sexo" value={form.sexo} onChange={(e) => setForm({ ...form, sexo: e.target.value })} fullWidth>
                    {['Masculino', 'Feminino', 'Outro', 'Não informado'].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                  </TextField>
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField select label="Turma de Ingresso" value={form.turma_ingresso_id} onChange={(e) => setForm({ ...form, turma_ingresso_id: e.target.value })} fullWidth>
                    <MenuItem value="">Selecionar depois</MenuItem>
                    {turmas.filter((t) => t.status === 'Aberta').map((t) => (
                      <MenuItem key={t.id} value={t.id}>{t.nome}</MenuItem>
                    ))}
                  </TextField>
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField select label="Status" value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} fullWidth>
                    {['Matriculado', 'Transferido', 'Trancado', 'Evadido', 'Formado'].map((s) => (
                      <MenuItem key={s} value={s}>{s}</MenuItem>
                    ))}
                  </TextField>
                </Grid>
              </Grid>
            )}

            {tab === 1 && (
              <Grid container spacing={2}>
                <Grid item xs={12} sm={4}>
                  <TextField label="Telefone" value={form.telefone} onChange={(e) => setForm({ ...form, telefone: e.target.value })} fullWidth />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField label="WhatsApp" value={form.whatsapp} onChange={(e) => setForm({ ...form, whatsapp: e.target.value })} fullWidth />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField label="E-mail" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} fullWidth />
                </Grid>
                <Grid item xs={12}><Divider /></Grid>
                <Grid item xs={6} sm={3}>
                  <TextField label="CEP" value={form.endereco.cep} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, cep: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={12} sm={6}>
                  <TextField label="Logradouro" value={form.endereco.logradouro} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, logradouro: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={6} sm={3}>
                  <TextField label="Número" value={form.endereco.numero} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, numero: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField label="Complemento" value={form.endereco.complemento} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, complemento: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={12} sm={3}>
                  <TextField label="Bairro" value={form.endereco.bairro} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, bairro: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={8} sm={3}>
                  <TextField label="Cidade" value={form.endereco.cidade} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, cidade: e.target.value } })} fullWidth />
                </Grid>
                <Grid item xs={4} sm={2}>
                  <TextField label="UF" inputProps={{ maxLength: 2 }} value={form.endereco.estado} onChange={(e) => setForm({ ...form, endereco: { ...form.endereco, estado: e.target.value.toUpperCase() } })} fullWidth />
                </Grid>
              </Grid>
            )}

            {tab === 2 && (
              <Grid container spacing={2}>
                {[
                  { key: 'pai', title: 'Dados do Pai' },
                  { key: 'mae', title: 'Dados da Mãe' },
                  { key: 'financeiro', title: 'Responsável Financeiro' },
                ].map((grp) => (
                  <React.Fragment key={grp.key}>
                    <Grid item xs={12}>
                      <Typography variant="subtitle2" color="primary.dark">{grp.title}</Typography>
                    </Grid>
                    <Grid item xs={12} sm={5}>
                      <TextField
                        label="Nome"
                        value={form[grp.key].nome}
                        onChange={(e) => setForm({ ...form, [grp.key]: { ...form[grp.key], nome: e.target.value } })}
                        fullWidth
                      />
                    </Grid>
                    <Grid item xs={6} sm={4}>
                      <TextField
                        label="Telefone"
                        value={form[grp.key].telefone}
                        onChange={(e) => setForm({ ...form, [grp.key]: { ...form[grp.key], telefone: e.target.value } })}
                        fullWidth
                      />
                    </Grid>
                    <Grid item xs={6} sm={3}>
                      <TextField
                        label="CPF"
                        value={form[grp.key].cpf}
                        onChange={(e) => setForm({ ...form, [grp.key]: { ...form[grp.key], cpf: e.target.value } })}
                        fullWidth
                      />
                    </Grid>
                  </React.Fragment>
                ))}
              </Grid>
            )}
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpen(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Salvar Aluno</Button>
          </DialogActions>
        </Box>
      </Dialog>

      {/* Modal Foto & Documentos */}
      <Dialog open={Boolean(docsModalAluno)} onClose={() => setDocsModalAluno(null)} maxWidth="sm" fullWidth>
        <DialogTitle>Pasta Digital — {docsModalAluno?.nome_completo}</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
            <Avatar src={docsModalAluno?.foto_path || undefined} sx={{ width: 64, height: 64 }} />
            <Button variant="outlined" component="label" startIcon={<CloudUpload />}>
              Atualizar Foto
              <input type="file" hidden accept="image/*" onChange={(e) => enviarFoto(docsModalAluno.id, e.target.files[0])} />
            </Button>
          </Box>
          <Divider sx={{ my: 2 }} />
          <Typography variant="subtitle2" sx={{ mb: 1 }}>Enviar Documento (RG, CPF, Histórico, Comprovante)</Typography>
          <Box component="form" onSubmit={enviarDocumento} sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 2 }}>
            <TextField size="small" label="Tipo Documento" value={tipoDoc} onChange={(e) => setTipoDoc(e.target.value)} required />
            <Button variant="outlined" component="label">
              {arquivoDoc ? arquivoDoc.name : 'Selecionar Arquivo'}
              <input type="file" hidden onChange={(e) => setArquivoDoc(e.target.files[0])} />
            </Button>
            <Button type="submit" variant="contained" disabled={!arquivoDoc}>Enviar</Button>
          </Box>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Tipo</TableCell>
                <TableCell>Arquivo</TableCell>
                <TableCell align="right">Baixar</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(docsModalAluno?.documentos || []).map((doc) => (
                <TableRow key={doc.id}>
                  <TableCell>{doc.tipo_documento}</TableCell>
                  <TableCell>{doc.nome_arquivo}</TableCell>
                  <TableCell align="right">
                    <IconButton
                      size="small"
                      color="primary"
                      onClick={() => downloadProtectedFile(`/api/alunos/${docsModalAluno.id}/documentos/${doc.id}/download`, doc.nome_arquivo)}
                    >
                      <Download fontSize="small" />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDocsModalAluno(null)}>Fechar</Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}
