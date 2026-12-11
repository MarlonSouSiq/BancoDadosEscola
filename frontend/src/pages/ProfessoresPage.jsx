import React, { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  Checkbox,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  Grid,
  IconButton,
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

const EMPTY = {
  nome: '',
  cpf: '',
  formacao: '',
  telefone: '',
  email: '',
  especialidade: '',
  criar_usuario: true,
  senha_inicial: 'prof123',
}

export default function ProfessoresPage() {
  const { hasPermission } = useAuth()
  const [professores, setProfessores] = useState([])
  const [open, setOpen] = useState(false)
  const [editId, setEditId] = useState(null)
  const [form, setForm] = useState(EMPTY)
  const [msg, setMsg] = useState({ type: '', text: '' })

  const carregar = () => {
    api.get('/api/professores').then((r) => setProfessores(r.data))
  }

  useEffect(() => {
    carregar()
  }, [])

  const salvar = async (e) => {
    e.preventDefault()
    try {
      if (editId) {
        await api.put(`/api/professores/${editId}`, form)
      } else {
        await api.post('/api/professores', form)
      }
      setMsg({ type: 'success', text: 'Professor salvo com sucesso!' })
      setOpen(false)
      carregar()
    } catch (err) {
      setMsg({ type: 'error', text: err?.response?.data?.detail || 'Erro ao salvar professor.' })
    }
  }

  const excluir = async (id) => {
    if (!window.confirm('Excluir professor?')) return
    await api.delete(`/api/professores/${id}`)
    carregar()
  }

  return (
    <Box>
      <PageHeader
        title="Cadastro de Professores"
        subtitle="Módulo 8 — Corpo docente, formação, especialidades e acesso ao portal"
        actions={
          hasPermission('professores', 'criar') && (
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => {
                setEditId(null)
                setForm(EMPTY)
                setOpen(true)
              }}
            >
              Novo Professor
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
                <TableCell>ID</TableCell>
                <TableCell>Nome</TableCell>
                <TableCell>CPF</TableCell>
                <TableCell>Formação</TableCell>
                <TableCell>Especialidade</TableCell>
                <TableCell>Telefone</TableCell>
                <TableCell>E-mail</TableCell>
                <TableCell align="right">Ações</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {professores.map((p) => (
                <TableRow key={p.id} hover>
                  <TableCell>{p.id}</TableCell>
                  <TableCell sx={{ fontWeight: 600 }}>{p.nome}</TableCell>
                  <TableCell>{p.cpf}</TableCell>
                  <TableCell>{p.formacao}</TableCell>
                  <TableCell>{p.especialidade}</TableCell>
                  <TableCell>{p.telefone || '-'}</TableCell>
                  <TableCell>{p.email}</TableCell>
                  <TableCell align="right">
                    {hasPermission('professores', 'editar') && (
                      <IconButton
                        size="small"
                        color="primary"
                        onClick={() => {
                          setEditId(p.id)
                          setForm({ ...EMPTY, ...p, criar_usuario: false })
                          setOpen(true)
                        }}
                      >
                        <Edit fontSize="small" />
                      </IconButton>
                    )}
                    {hasPermission('professores', 'excluir') && (
                      <IconButton size="small" color="error" onClick={() => excluir(p.id)}>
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
        <DialogTitle>{editId ? 'Editar Professor' : 'Novo Professor'}</DialogTitle>
        <Box component="form" onSubmit={salvar}>
          <DialogContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={8}>
                <TextField label="Nome Completo" value={form.nome} onChange={(e) => setForm({ ...form, nome: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={12} sm={4}>
                <TextField label="CPF" value={form.cpf} onChange={(e) => setForm({ ...form, cpf: e.target.value })} fullWidth required disabled={Boolean(editId)} />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="Formação" value={form.formacao} onChange={(e) => setForm({ ...form, formacao: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="Especialidade" value={form.especialidade} onChange={(e) => setForm({ ...form, especialidade: e.target.value })} fullWidth required />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="Telefone" value={form.telefone} onChange={(e) => setForm({ ...form, telefone: e.target.value })} fullWidth />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField label="E-mail" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} fullWidth required />
              </Grid>
              {!editId && (
                <Grid item xs={12}>
                  <FormControlLabel
                    control={<Checkbox checked={form.criar_usuario} onChange={(e) => setForm({ ...form, criar_usuario: e.target.checked })} />}
                    label="Criar conta de acesso (perfil Professor) automaticamente"
                  />
                </Grid>
              )}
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
