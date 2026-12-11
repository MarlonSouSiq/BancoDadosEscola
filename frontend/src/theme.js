import { createTheme } from '@mui/material/styles'

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#3b82f6',
      light: '#60a5fa',
      dark: '#2563eb',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#06b6d4',
      light: '#38bdf8',
      dark: '#0891b2',
      contrastText: '#ffffff',
    },
    background: {
      default: '#2f3640',
      paper: '#3d4552',
    },
    text: {
      primary: '#f8fafc',
      secondary: '#cbd5e1',
    },
    divider: '#545e6e',
    success: {
      main: '#10b981',
      light: '#34d399',
      dark: '#059669',
    },
    warning: {
      main: '#f59e0b',
      light: '#fbbf24',
      dark: '#d97706',
    },
    error: {
      main: '#ef4444',
      light: '#f87171',
      dark: '#dc2626',
    },
  },
  typography: {
    fontFamily: '"Inter", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
    h4: { fontWeight: 700, letterSpacing: '-0.02em', color: '#f8fafc' },
    h5: { fontWeight: 700, letterSpacing: '-0.01em', color: '#f8fafc' },
    h6: { fontWeight: 600, color: '#f8fafc' },
    button: { textTransform: 'none', fontWeight: 600 },
  },
  shape: {
    borderRadius: 10,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundColor: '#2f3640',
          color: '#f8fafc',
        },
      },
    },
    MuiPaper: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: {
          backgroundColor: '#3d4552',
          border: '1px solid #545e6e',
          backgroundImage: 'none',
        },
      },
    },
    MuiCard: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: {
          backgroundColor: '#3d4552',
          border: '1px solid #545e6e',
          borderRadius: 12,
          transition: 'border-color 0.2s ease, transform 0.2s ease',
          '&:hover': {
            borderColor: '#6b778a',
          },
        },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: '#313843',
          color: '#f8fafc',
          '& .MuiOutlinedInput-notchedOutline': {
            borderColor: '#545e6e',
          },
          '&:hover .MuiOutlinedInput-notchedOutline': {
            borderColor: '#6b778a',
          },
          '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
            borderColor: '#38bdf8',
          },
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          minHeight: 38,
        },
        containedPrimary: {
          background: 'linear-gradient(135deg, #2563eb, #3b82f6)',
          boxShadow: '0 4px 12px rgba(37, 99, 235, 0.3)',
          '&:hover': {
            background: 'linear-gradient(135deg, #1d4ed8, #2563eb)',
          },
        },
        containedSuccess: {
          background: 'linear-gradient(135deg, #059669, #10b981)',
          color: '#ffffff',
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          backgroundColor: '#333b47',
          color: '#38bdf8',
          fontWeight: 700,
          fontSize: '0.78rem',
          textTransform: 'uppercase',
          letterSpacing: '0.05em',
          borderBottom: '1px solid #545e6e',
          whiteSpace: 'nowrap',
        },
        body: {
          borderBottom: '1px solid #545e6e',
          color: '#f8fafc',
        },
      },
    },
    MuiTableRow: {
      styleOverrides: {
        root: {
          '&.MuiTableRow-hover:hover': {
            backgroundColor: '#4a5464',
          },
        },
      },
    },
    MuiDialog: {
      styleOverrides: {
        backdrop: {
          backgroundColor: 'rgba(35, 41, 49, 0.75)',
          backdropFilter: 'blur(6px)',
        },
        paper: {
          backgroundColor: '#3d4552',
          border: '1px solid #545e6e',
          borderRadius: 16,
          boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.35)',
        },
      },
    },
    MuiMenu: {
      styleOverrides: {
        paper: {
          backgroundColor: '#3d4552',
          border: '1px solid #545e6e',
          boxShadow: '0 10px 25px rgba(0, 0, 0, 0.3)',
        },
      },
    },
    MuiMenuItem: {
      styleOverrides: {
        root: {
          '&:hover': {
            backgroundColor: '#4a5464',
          },
          '&.Mui-selected': {
            backgroundColor: 'rgba(59, 130, 246, 0.22)',
            color: '#38bdf8',
          },
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          backgroundColor: '#3d4552',
          borderRight: '1px solid #545e6e',
        },
      },
    },
  },
})

export default theme
