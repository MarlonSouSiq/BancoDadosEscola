import React, { useEffect, useState } from 'react'
import {
  Alert,
  Avatar,
  Box,
  Card,
  CardContent,
  Grid,
  MenuItem,
  TextField,
  Typography,
} from '@mui/material'
import {
  AttachMoney,
  CheckCircle,
  Class as ClassIcon,
  MenuBook,
  People,
  ReportProblem,
  WarningAmber,
} from '@mui/icons-material'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import api from '../api/client'
import PageHeader from '../components/PageHeader'

const PIE_COLORS = ['#6366f1', '#06b6d4', '#8b5cf6', '#f59e0b', '#10b981']

function KpiCard({ title, value, icon, color = '#3b82f6', subtitle }) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 2 }}>
        <Box>
          <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            {title}
          </Typography>
          <Typography variant="h4" sx={{ mt: 0.5, color: 'text.primary' }}>
            {value}
          </Typography>
          {subtitle && (
            <Typography variant="caption" color="text.secondary">
              {subtitle}
            </Typography>
          )}
        </Box>
        <Avatar sx={{ bgcolor: `${color}22`, color, border: `1px solid ${color}44`, width: 48, height: 48, borderRadius: '10px' }}>{icon}</Avatar>
      </CardContent>
    </Card>
  )
}

export default function DashboardPage() {
  const [anoLetivo, setAnoLetivo] = useState(2026)
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api
      .get(`/api/dashboard?ano_letivo=${anoLetivo}`)
      .then((res) => setData(res.data))
      .catch((err) => setError(err?.response?.data?.detail || 'Erro ao carregar indicadores.'))
  }, [anoLetivo])

  const formatMoney = (v) =>
    Number(v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

  return (
    <Box>
      <PageHeader
        title="Painel Gerencial da Escola Técnica"
        subtitle="Visão integrada de indicadores acadêmicos e financeiros"
        actions={
          <TextField
            select
            size="small"
            label="Ano Letivo"
            value={anoLetivo}
            onChange={(e) => setAnoLetivo(Number(e.target.value))}
            sx={{ minWidth: 130 }}
          >
            {[2024, 2025, 2026, 2027, 2028].map((ano) => (
              <MenuItem key={ano} value={ano}>
                {ano}
              </MenuItem>
            ))}
          </TextField>
        }
      />

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      {data && (
        <>
          <Grid container spacing={2.5} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={6} md={4} lg={3}>
              <KpiCard title="Total de Alunos" value={data.total_alunos} icon={<People />} color="#3b82f6" />
            </Grid>
            <Grid item xs={12} sm={6} md={4} lg={3}>
              <KpiCard title="Total de Cursos" value={data.total_cursos} icon={<MenuBook />} color="#06b6d4" />
            </Grid>
            <Grid item xs={12} sm={6} md={4} lg={3}>
              <KpiCard title="Total de Turmas" value={data.total_turmas} icon={<ClassIcon />} color="#8b5cf6" />
            </Grid>
            <Grid item xs={12} sm={6} md={4} lg={3}>
              <KpiCard
                title="Receita Mensal"
                value={formatMoney(data.receita_mensal)}
                subtitle={`Previsto mês: ${formatMoney(data.receita_prevista_mes)}`}
                icon={<AttachMoney />}
                color="#10b981"
              />
            </Grid>
            <Grid item xs={12} sm={6} md={4}>
              <KpiCard title="Alunos Aprovados" value={data.alunos_aprovados} icon={<CheckCircle />} color="#10b981" />
            </Grid>
            <Grid item xs={12} sm={6} md={4}>
              <KpiCard title="Alunos Reprovados" value={data.alunos_reprovados} icon={<ReportProblem />} color="#ec4899" />
            </Grid>
            <Grid item xs={12} sm={12} md={4}>
              <KpiCard title="Inadimplentes" value={data.inadimplentes} icon={<WarningAmber />} color="#f59e0b" />
            </Grid>
          </Grid>

          <Grid container spacing={2.5}>
            <Grid item xs={12} lg={7}>
              <Card sx={{ height: 360 }}>
                <CardContent sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                  <Typography variant="h6" sx={{ mb: 1.5 }}>
                    Gráfico Financeiro ({anoLetivo}) — Recebido x Aberto x Atrasado
                  </Typography>
                  <Box sx={{ flexGrow: 1, minHeight: 260 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={data.grafico_financeiro}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#545e6e" />
                        <XAxis dataKey="referencia" stroke="#cbd5e1" />
                        <YAxis stroke="#cbd5e1" />
                        <Tooltip
                          contentStyle={{ backgroundColor: '#3d4552', border: '1px solid #545e6e', color: '#f8fafc', borderRadius: 8 }}
                          formatter={(val) => formatMoney(val)}
                        />
                        <Legend wrapperStyle={{ color: '#cbd5e1' }} />
                        <Bar dataKey="recebido" name="Recebido" fill="#10b981" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="aberto" name="Em Aberto" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="atrasado" name="Atrasado" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} lg={5}>
              <Card sx={{ height: 360 }}>
                <CardContent sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                  <Typography variant="h6" sx={{ mb: 1.5 }}>
                    Gráfico Acadêmico — Situação das Notas
                  </Typography>
                  <Box sx={{ flexGrow: 1, minHeight: 260 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={data.grafico_academico}
                          dataKey="quantidade"
                          nameKey="status"
                          cx="50%"
                          cy="50%"
                          outerRadius={95}
                          label
                        >
                          {data.grafico_academico.map((entry, idx) => (
                            <Cell key={entry.status} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                          ))}
                        </Pie>
                        <Tooltip contentStyle={{ backgroundColor: '#3d4552', border: '1px solid #545e6e', color: '#f8fafc', borderRadius: 8 }} />
                        <Legend wrapperStyle={{ color: '#cbd5e1' }} />
                      </PieChart>
                    </ResponsiveContainer>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </>
      )}
    </Box>
  )
}
