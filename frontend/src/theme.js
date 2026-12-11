import { createTheme } from '@mui/material/styles'

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#3F5873',
      light: '#5C7694',
      dark: '#2A3C50',
      contrastText: '#FFFFFF',
    },
    secondary: {
      main: '#5F6C7B',
      light: '#7E8B9A',
      dark: '#3F4A56',
      contrastText: '#FFFFFF',
    },
    background: {
      default: '#DCE0E6',
      paper: '#F4F5F7',
    },
    text: {
      primary: '#1E242B',
      secondary: '#4F5A66',
    },
    divider: '#C7CDD6',
    success: {
      main: '#2E7D5B',
    },
    warning: {
      main: '#B7791F',
    },
    error: {
      main: '#B83B3B',
    },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h4: { fontWeight: 700, letterSpacing: '-0.02em' },
    h5: { fontWeight: 700, letterSpacing: '-0.01em' },
    h6: { fontWeight: 600 },
    button: { textTransform: 'none', fontWeight: 600 },
  },
  shape: {
    borderRadius: 10,
  },
  components: {
    MuiPaper: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: {
          border: '1px solid #C7CDD6',
          backgroundImage: 'none',
        },
      },
    },
    MuiCard: {
      defaultProps: { elevation: 0 },
      styleOverrides: {
        root: {
          border: '1px solid #C7CDD6',
          backgroundColor: '#F4F5F7',
          boxShadow: '0 2px 6px rgba(30, 36, 43, 0.06)',
        },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          backgroundColor: '#FAFBFD',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          minHeight: 38,
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          backgroundColor: '#E5E9EF',
          color: '#262E37',
          fontWeight: 700,
          borderBottom: '2px solid #C7CDD6',
          whiteSpace: 'nowrap',
        },
      },
    },
  },
})

export default theme
