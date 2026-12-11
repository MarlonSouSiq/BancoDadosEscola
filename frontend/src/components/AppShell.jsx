import React, { useState } from 'react'
import {
  AppBar,
  Avatar,
  Box,
  Button,
  Chip,
  Collapse,
  Container,
  Divider,
  Drawer,
  IconButton,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Menu,
  MenuItem,
  Toolbar,
  Typography,
  useMediaQuery,
  useTheme,
} from '@mui/material'
import {
  AccountBalance as FinanceIcon,
  AdminPanelSettings as AdminIcon,
  Assessment as ReportIcon,
  Dashboard as DashboardIcon,
  ExpandLess,
  ExpandMore,
  FolderShared as CadastrosIcon,
  KeyboardArrowDown as ArrowDownIcon,
  Logout as LogoutIcon,
  Menu as MenuIcon,
  School as SchoolIcon,
} from '@mui/icons-material'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const MENU_GROUPS = [
  {
    key: 'cadastros',
    label: 'Cadastros',
    icon: <CadastrosIcon fontSize="small" />,
    items: [
      { label: 'Cursos', path: '/cursos', perm: ['cursos', 'visualizar'] },
      { label: 'Séries', path: '/series', perm: ['series', 'visualizar'] },
      { label: 'Turmas', path: '/turmas', perm: ['turmas', 'visualizar'] },
      { label: 'Disciplinas', path: '/disciplinas', perm: ['disciplinas', 'visualizar'] },
      { label: 'Professores', path: '/professores', perm: ['professores', 'visualizar'] },
      { label: 'Alunos', path: '/alunos', perm: ['alunos', 'visualizar'] },
    ],
  },
  {
    key: 'academico',
    label: 'Acadêmico',
    icon: <SchoolIcon fontSize="small" />,
    items: [
      { label: 'Matrículas', path: '/matriculas', perm: ['matriculas', 'visualizar'] },
      { label: 'Notas', path: '/notas', perm: ['notas', 'visualizar'] },
      { label: 'Frequência', path: '/frequencia', perm: ['frequencia', 'visualizar'] },
      { label: 'Histórico Escolar', path: '/historico', perm: ['matriculas', 'visualizar'] },
      { label: 'Conteúdo Programático', path: '/conteudos', perm: ['conteudos', 'visualizar'] },
    ],
  },
  {
    key: 'financeiro',
    label: 'Financeiro',
    icon: <FinanceIcon fontSize="small" />,
    items: [
      { label: 'Mensalidades', path: '/financeiro/mensalidades', perm: ['financeiro', 'visualizar'] },
      { label: 'Recebimentos', path: '/financeiro/recebimentos', perm: ['financeiro', 'receber'] },
      { label: 'Inadimplência', path: '/financeiro/inadimplencia', perm: ['financeiro', 'visualizar'] },
    ],
  },
  {
    key: 'relatorios',
    label: 'Relatórios',
    icon: <ReportIcon fontSize="small" />,
    items: [
      { label: 'Boletim', path: '/relatorios?tipo=boletim', perm: ['relatorios', 'visualizar'] },
      { label: 'Histórico', path: '/relatorios?tipo=historico', perm: ['relatorios', 'visualizar'] },
      { label: 'Financeiro', path: '/relatorios?tipo=pagamentos', perm: ['relatorios', 'visualizar'] },
      { label: 'Todos os Relatórios (PDF/Excel)', path: '/relatorios', perm: ['relatorios', 'visualizar'] },
    ],
  },
  {
    key: 'administracao',
    label: 'Administração',
    icon: <AdminIcon fontSize="small" />,
    items: [
      { label: 'Usuários', path: '/admin/usuarios', perm: ['usuarios', 'visualizar'] },
      { label: 'Permissões', path: '/admin/permissoes', perm: ['usuarios', 'visualizar'] },
      { label: 'Backup', path: '/admin/backup', perm: ['backups', 'gerenciar'] },
      { label: 'Configurações & Auditoria', path: '/admin/configuracoes', perm: ['configuracoes', 'gerenciar'] },
    ],
  },
]

export default function AppShell({ children }) {
  const { user, logout, hasPermission } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const theme = useTheme()
  const isMobile = useMediaQuery(theme.breakpoints.down('md'))

  const [drawerOpen, setDrawerOpen] = useState(false)
  const [openMobileGroups, setOpenMobileGroups] = useState({ cadastros: true })
  const [anchorMap, setAnchorMap] = useState({})
  const [userMenuAnchor, setUserMenuAnchor] = useState(null)

  const visibleGroups = MENU_GROUPS.map((group) => ({
    ...group,
    items: group.items.filter((item) => !item.perm || hasPermission(item.perm[0], item.perm[1])),
  })).filter((g) => g.items.length > 0)

  const handleOpenMenu = (key, event) => {
    setAnchorMap((prev) => ({ ...prev, [key]: event.currentTarget }))
  }

  const handleCloseMenu = (key) => {
    setAnchorMap((prev) => ({ ...prev, [key]: null }))
  }

  const handleNavigate = (path, key) => {
    if (key) handleCloseMenu(key)
    setDrawerOpen(false)
    navigate(path)
  }

  return (
    <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', bgcolor: 'background.default' }}>
      <AppBar
        position="sticky"
        elevation={0}
        sx={{
          background: 'rgba(61, 69, 82, 0.88)',
          backdropFilter: 'blur(12px)',
          borderBottom: '1px solid #545e6e',
          color: '#f8fafc',
        }}
      >
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ gap: 1, minHeight: 64 }}>
            {isMobile && (
              <IconButton edge="start" color="inherit" onClick={() => setDrawerOpen(true)} aria-label="Abrir menu">
                <MenuIcon />
              </IconButton>
            )}

            <Box
              onClick={() => navigate('/')}
              sx={{
                display: 'flex',
                alignItems: 'center',
                gap: 1.2,
                cursor: 'pointer',
                mr: 2,
              }}
            >
              <Avatar
                sx={{
                  background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
                  boxShadow: '0 4px 14px rgba(59, 130, 246, 0.4)',
                  color: '#ffffff',
                  width: 38,
                  height: 38,
                  borderRadius: '10px',
                }}
              >
                <SchoolIcon fontSize="small" />
              </Avatar>
              <Box>
                <Typography
                  variant="subtitle1"
                  sx={{
                    fontWeight: 700,
                    lineHeight: 1.1,
                    background: 'linear-gradient(to right, #f8fafc, #94a3b8)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                  }}
                >
                  Escola Técnica
                </Typography>
                <Typography variant="caption" sx={{ color: '#cbd5e1', display: 'block' }}>
                  ERP Educacional
                </Typography>
              </Box>
            </Box>

            {!isMobile && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, flexGrow: 1 }}>
                <Button
                  startIcon={<DashboardIcon fontSize="small" />}
                  onClick={() => navigate('/')}
                  sx={{
                    color: location.pathname === '/' ? '#38bdf8' : '#cbd5e1',
                    bgcolor: location.pathname === '/' ? 'rgba(59, 130, 246, 0.18)' : 'transparent',
                    '&:hover': { bgcolor: 'rgba(59, 130, 246, 0.14)', color: '#f8fafc' },
                  }}
                >
                  Dashboard
                </Button>

                {visibleGroups.map((group) => {
                  const isActiveGroup = group.items.some((i) => location.pathname.startsWith(i.path.split('?')[0]))
                  return (
                    <React.Fragment key={group.key}>
                      <Button
                        startIcon={group.icon}
                        endIcon={<ArrowDownIcon fontSize="small" />}
                        onClick={(e) => handleOpenMenu(group.key, e)}
                        sx={{
                          color: isActiveGroup ? '#38bdf8' : '#cbd5e1',
                          bgcolor: isActiveGroup ? 'rgba(59, 130, 246, 0.18)' : 'transparent',
                          '&:hover': { bgcolor: 'rgba(59, 130, 246, 0.14)', color: '#f8fafc' },
                        }}
                      >
                        {group.label}
                      </Button>
                      <Menu
                        anchorEl={anchorMap[group.key]}
                        open={Boolean(anchorMap[group.key])}
                        onClose={() => handleCloseMenu(group.key)}
                        PaperProps={{ sx: { minWidth: 220, mt: 0.5 } }}
                      >
                        {group.items.map((item) => (
                          <MenuItem
                            key={item.path}
                            selected={location.pathname + location.search === item.path}
                            onClick={() => handleNavigate(item.path, group.key)}
                          >
                            {item.label}
                          </MenuItem>
                        ))}
                      </Menu>
                    </React.Fragment>
                  )
                })}
              </Box>
            )}

            <Box sx={{ ml: 'auto', display: 'flex', alignItems: 'center', gap: 1 }}>
              <Chip
                size="small"
                label={user?.perfil_nome || 'Usuário'}
                variant="outlined"
                sx={{
                  display: { xs: 'none', sm: 'inline-flex' },
                  color: '#38bdf8',
                  borderColor: 'rgba(56, 189, 248, 0.4)',
                  bgcolor: 'rgba(6, 182, 212, 0.12)',
                }}
              />
              <Button
                onClick={(e) => setUserMenuAnchor(e.currentTarget)}
                sx={{ gap: 1, px: 1, color: '#f8fafc' }}
              >
                <Avatar sx={{ width: 30, height: 30, bgcolor: '#8b5cf6', color: '#ffffff', fontSize: 13 }}>
                  {(user?.nome || 'U').charAt(0).toUpperCase()}
                </Avatar>
                <Typography variant="body2" sx={{ fontWeight: 600, display: { xs: 'none', sm: 'block' } }}>
                  {user?.nome?.split(' ')[0]}
                </Typography>
              </Button>
              <Menu
                anchorEl={userMenuAnchor}
                open={Boolean(userMenuAnchor)}
                onClose={() => setUserMenuAnchor(null)}
              >
                <Box sx={{ px: 2, py: 1 }}>
                  <Typography variant="subtitle2">{user?.nome}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    {user?.email}
                  </Typography>
                </Box>
                <Divider />
                <MenuItem
                  onClick={() => {
                    setUserMenuAnchor(null)
                    logout()
                    navigate('/login')
                  }}
                >
                  <ListItemIcon>
                    <LogoutIcon fontSize="small" color="error" />
                  </ListItemIcon>
                  Sair do Sistema
                </MenuItem>
              </Menu>
            </Box>
          </Toolbar>
        </Container>
      </AppBar>

      {/* Drawer Mobile */}
      <Drawer anchor="left" open={drawerOpen} onClose={() => setDrawerOpen(false)}>
        <Box sx={{ width: 280, p: 1.5 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.2, p: 1, mb: 1 }}>
            <Avatar sx={{ bgcolor: 'primary.main' }}>
              <SchoolIcon />
            </Avatar>
            <Box>
              <Typography variant="subtitle1" fontWeight={700}>
                Escola Técnica
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {user?.perfil_nome}
              </Typography>
            </Box>
          </Box>
          <Divider sx={{ mb: 1 }} />
          <List dense>
            <ListItemButton selected={location.pathname === '/'} onClick={() => handleNavigate('/')}>
              <ListItemIcon>
                <DashboardIcon fontSize="small" />
              </ListItemIcon>
              <ListItemText primary="Dashboard" />
            </ListItemButton>

            {visibleGroups.map((group) => {
              const isOpen = Boolean(openMobileGroups[group.key])
              return (
                <React.Fragment key={group.key}>
                  <ListItemButton
                    onClick={() =>
                      setOpenMobileGroups((prev) => ({ ...prev, [group.key]: !prev[group.key] }))
                    }
                  >
                    <ListItemIcon>{group.icon}</ListItemIcon>
                    <ListItemText primary={group.label} />
                    {isOpen ? <ExpandLess /> : <ExpandMore />}
                  </ListItemButton>
                  <Collapse in={isOpen} timeout="auto" unmountOnExit>
                    <List component="div" disablePadding dense>
                      {group.items.map((item) => (
                        <ListItemButton
                          key={item.path}
                          sx={{ pl: 4 }}
                          selected={location.pathname === item.path}
                          onClick={() => handleNavigate(item.path)}
                        >
                          <ListItemText primary={item.label} />
                        </ListItemButton>
                      ))}
                    </List>
                  </Collapse>
                </React.Fragment>
              )
            })}
          </List>
        </Box>
      </Drawer>

      <Container maxWidth="xl" sx={{ py: 3, flexGrow: 1 }}>
        {children}
      </Container>
    </Box>
  )
}
