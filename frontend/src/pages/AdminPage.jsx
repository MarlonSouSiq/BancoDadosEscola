import React, { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Checkbox,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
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
import { Add, Backup, Download, Save } from '@mui/icons-material'
import api, { downloadProtectedFile } from '../api/client'
import PageHeader from '../components/PageHeader'

const TAB_MAP = {
  usuarios: 0,
  permissoes: 1,
  backup: 2,
  configuracoes: 3,
}

export default function AdminPage({ secao = 'usuarios' }) {
  const [tab, setTab] = useState(TAB_MAP[secao] ?? 0)
  const [usuarios, setUsuarios] = useState([])
  const [perfis, setPerfis] = useState([])
  const [perfilSel, setPerfilSel] = useState('')
  const [permissoes, setPermissoes] = useState([])
  const [backups, setBackups] = useState([])
  const [configs, setConfigs] = useState([])
  const [logs, setLogs] = useState([])
  const [statusAmb, setStatusAmb] = useState(null)

  const [openUser, setOpenUser] = useState(false)
  const [userForm, setUserForm] = useState({ nome: '', email: '', username: '', senha: '', perfil_id: '' })
  const [msg, setMsg] = useState({ type: '', text: '' })

  useEffect(() => {
    setTab(TAB_MAP[secao] ?? 0)
  }, [secao])

  const carregar = () => {
    api.get('/api/auth/usuarios').then((r) => setUsuarios(r.data)).catch(() => {})
    api.get('/api/auth/perfis').then((r) => {
      setPerfis(r.data)
      if (r.data.length && !perfilSel) setPerfilSel(r.data[0].id)
    }).catch(() => {})
    api.get('/api/admin/backups').then((r) => setBackups(r.data)).catch(() => {})
    api.get('/api/admin/configuracoes').then((r) => setConfigs(r.data)).catch(() => {})
    api.get('/api/admin/auditoria?limit=50').then((r) => setLogs(r.data)).catch(() => {})
    api.get('/api/admin/status-ambiente').then((r) => setStatusAmb(r.data)).catch(() => {})
  }

  useEffect(() => {
    carregar()
  }, [])

  useEffect(() => {
    if (perfilSel) {
      api.get(`/api/auth/perfis/${perfilSel}/permissoes`).then((r) => setPermissoes(r.data)).catch(() => {})
    }
  }, [perfilSel])

  const criarUsuario = async (e) => {
    e.preventDefault()
    try {
      await api.post('/api/auth/usuarios', { ...userForm, perfil_id: Number(userForm.perfil_id) })
      setMsg({ type: 'success', text: 'Usuário criado com sucesso!' })
      setOpenUser(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao criar usuário.' })
    }
  }

  const salvarPermissoes = async () => {
    try {
      await api.put(
        `/api/auth/perfis/${perfilSel}/permissoes`,
        permissoes.map((p) => ({ permissao_id: p.permissao_id, permitido: p.permitido }))
      )
      setMsg({ type: 'success', text: 'Matriz de permissões salva!' })
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar permissões.' })
    }
  }

  const executarBackup = async () => {
    const r = await api.post('/api/admin/backups/executar')
    setMsg({ type: r.data.status === 'Sucesso' ? 'success' : 'error', text: `Backup ${r.data.nome_arquivo}: ${r.data.mensagem}` })
    carregar()
  }

  const salvarConfigs = async () => {
    await api.put('/api/admin/configuracoes', configs.map((c) => ({ chave: c.chave, valor: c.valor })))
    setMsg({ type: 'success', text: 'Configurações atualizadas!' })
  }

  return (
    <Box>
      <PageHeader
        title="Administração, Segurança e Auditoria"
        subtitle="Módulo 14 — Usuários, Perfis, Permissões, Backups Automáticos, Configurações e Logs"
      />

      {msg.text && <Alert severity={msg.type} onClose={() => setMsg({ type: '', text: '' })} sx={{ mb: 2 }}>{msg.text}</Alert>}

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 3, borderBottom: 1, borderColor: 'divider' }} variant="scrollable">
        <Tab label="Usuários" />
        <Tab label="Permissões por Perfil" />
        <Tab label="Backups" />
        <Tab label="Configurações & Auditoria" />
      </Tabs>

      {tab === 0 && (
        <Card>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="h6">Usuários do Sistema</Typography>
              <Button variant="contained" startIcon={<Add />} onClick={() => setOpenUser(true)}>Novo Usuário</Button>
            </Box>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Nome</TableCell>
                    <TableCell>Username</TableCell>
                    <TableCell>E-mail</TableCell>
                    <TableCell>Perfil</TableCell>
                    <TableCell>Ativo</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {usuarios.map((u) => (
                    <TableRow key={u.id}>
                      <TableCell sx={{ fontWeight: 600 }}>{u.nome}</TableCell>
                      <TableCell>{u.username}</TableCell>
                      <TableCell>{u.email}</TableCell>
                      <TableCell><Chip size="small" label={u.perfil_nome} color="primary" variant="outlined" /></TableCell>
                      <TableCell><Chip size="small" label={u.ativo ? 'Ativo' : 'Inativo'} color={u.ativo ? 'success' : 'default'} /></TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {tab === 1 && (
        <Card>
          <CardContent>
            <Box sx={{ display: 'flex', gap: 2, mb: 2, flexWrap: 'wrap', alignItems: 'center' }}>
              <TextField select size="small" label="Selecionar Perfil" value={perfilSel} onChange={(e) => setPerfilSel(e.target.value)} sx={{ minWidth: 240 }}>
                {perfis.map((p) => <MenuItem key={p.id} value={p.id}>{p.nome}</MenuItem>)}
              </TextField>
              <Button variant="contained" startIcon={<Save />} onClick={salvarPermissoes}>
                Salvar Permissões
              </Button>
            </Box>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Módulo</TableCell>
                    <TableCell>Ação</TableCell>
                    <TableCell>Descrição</TableCell>
                    <TableCell align="center">Permitido</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {permissoes.map((p) => (
                    <TableRow key={p.permissao_id}>
                      <TableCell sx={{ fontWeight: 600 }}>{p.modulo}</TableCell>
                      <TableCell>{p.acao}</TableCell>
                      <TableCell>{p.descricao}</TableCell>
                      <TableCell align="center">
                        <Checkbox
                          checked={p.permitido}
                          onChange={(e) =>
                            setPermissoes((prev) =>
                              prev.map((item) =>
                                item.permissao_id === p.permissao_id
                                  ? { ...item, permitido: e.target.checked }
                                  : item
                              )
                            )
                          }
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {tab === 2 && (
        <Card>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2, flexWrap: 'wrap', gap: 1 }}>
              <Box>
                <Typography variant="h6">Backups do Banco de Dados</Typography>
                <Typography variant="caption" color="text.secondary">
                  Agendamento automático diário ativo às 02:00 em C:\BancoDeDadosEscola\backups
                </Typography>
              </Box>
              <Button variant="contained" startIcon={<Backup />} onClick={executarBackup}>
                Executar Backup Agora
              </Button>
            </Box>
            <TableContainer>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Data/Hora</TableCell>
                    <TableCell>Arquivo</TableCell>
                    <TableCell>Tipo</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Mensagem</TableCell>
                    <TableCell align="right">Baixar</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {backups.map((b) => (
                    <TableRow key={b.id}>
                      <TableCell>{new Date(b.created_at).toLocaleString('pt-BR')}</TableCell>
                      <TableCell>{b.nome_arquivo}</TableCell>
                      <TableCell>{b.tipo}</TableCell>
                      <TableCell><Chip size="small" label={b.status} color={b.status === 'Sucesso' ? 'success' : 'error'} /></TableCell>
                      <TableCell>{b.mensagem}</TableCell>
                      <TableCell align="right">
                        <Button size="small" startIcon={<Download />} onClick={() => downloadProtectedFile(`/api/admin/backups/${b.id}/download`, b.nome_arquivo)}>
                          ZIP
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      {tab === 3 && (
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="h6">Configurações do Sistema</Typography>
                  <Button variant="contained" size="small" startIcon={<Save />} onClick={salvarConfigs}>
                    Salvar
                  </Button>
                </Box>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5 }}>
                  {configs.map((c) => (
                    <TextField
                      key={c.chave}
                      size="small"
                      label={c.descricao || c.chave}
                      value={c.valor}
                      onChange={(e) =>
                        setConfigs((prev) =>
                          prev.map((item) => (item.chave === c.chave ? { ...item, valor: e.target.value } : item))
                        )
                      }
                      fullWidth
                    />
                  ))}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card sx={{ mb: 2 }}>
              <CardContent>
                <Typography variant="h6" sx={{ mb: 1 }}>Ambiente & Integração Supabase</Typography>
                {statusAmb && (
                  <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
                    <Typography variant="body2"><strong>Banco:</strong> {statusAmb.banco}</Typography>
                    <Typography variant="body2"><strong>Supabase Storage:</strong> {statusAmb.supabase_storage_integrado ? 'Conectado' : 'Modo Local (Pronto para nuvem)'}</Typography>
                    <Typography variant="caption" color="text.secondary">Diretório raiz: {statusAmb.diretorios?.base}</Typography>
                  </Box>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardContent>
                <Typography variant="h6" sx={{ mb: 1.5 }}>Logs de Auditoria Recentes</Typography>
                <TableContainer sx={{ maxHeight: 360 }}>
                  <Table size="small" stickyHeader>
                    <TableHead>
                      <TableRow>
                        <TableCell>Data</TableCell>
                        <TableCell>Usuário</TableCell>
                        <TableCell>Módulo</TableCell>
                        <TableCell>Ação</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {logs.map((l) => (
                        <TableRow key={l.id}>
                          <TableCell>{new Date(l.created_at).toLocaleString('pt-BR')}</TableCell>
                          <TableCell>{l.usuario_nome}</TableCell>
                          <TableCell>{l.modulo}</TableCell>
                          <TableCell>{l.acao}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      <Dialog open={openUser} onClose={() => setOpenUser(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Novo Usuário</DialogTitle>
        <Box component="form" onSubmit={criarUsuario}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12}><TextField label="Nome" value={userForm.nome} onChange={(e) => setUserForm({ ...userForm, nome: e.target.value })} fullWidth required /></Grid>
              <Grid item xs={12}><TextField label="Username" value={userForm.username} onChange={(e) => setUserForm({ ...userForm, username: e.target.value })} fullWidth required /></Grid>
              <Grid item xs={12}><TextField label="E-mail" type="email" value={userForm.email} onChange={(e) => setUserForm({ ...userForm, email: e.target.value })} fullWidth required /></Grid>
              <Grid item xs={12}><TextField label="Senha" type="password" value={userForm.senha} onChange={(e) => setUserForm({ ...userForm, senha: e.target.value })} fullWidth required /></Grid>
              <Grid item xs={12}>
                <TextField select label="Perfil" value={userForm.perfil_id} onChange={(e) => setUserForm({ ...userForm, perfil_id: e.target.value })} fullWidth required>
                  {perfis.map((p) => <MenuItem key={p.id} value={p.id}>{p.nome}</MenuItem>)}
                </TextField>
              </Grid>
            </Grid>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenUser(false)}>Cancelar</Button>
            <Button type="submit" variant="contained">Criar</Button>
          </DialogActions>
        </Box>
      </Dialog>
    </Box>
  )
}
