import { createTheme } from '@mui/material/styles';

// A more vibrant and interesting dark theme
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#f44336', // A strong, classic red
      light: '#e57373',
      dark: '#d32f2f',
    },
    secondary: {
      main: '#00e5ff', // A vibrant, electric blue
    },
    background: {
      default: '#121212', // Standard dark theme background
      paper: 'rgba(30, 30, 30, 0.8)', // Semi-transparent paper for a "glass" effect
    },
    text: {
      primary: '#ffffff',
      secondary: '#b0bec5',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 700,
      color: '#f44336', // Use the new red color for headers
    },
    h5: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 16, // Slightly more rounded corners
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          borderRadius: 12,
          padding: '10px 20px',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          // Glassmorphism effect
          backgroundColor: 'rgba(40, 40, 40, 0.7)',
          backdropFilter: 'blur(10px)',
          boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.37)',
          border: '1px solid rgba(255, 255, 255, 0.18)',
          borderRadius: 16,
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 12,
            backgroundColor: 'rgba(0, 0, 0, 0.2)',
            '& fieldset': {
              borderColor: 'rgba(255, 255, 255, 0.2)',
            },
            '&:hover fieldset': {
              borderColor: '#00e5ff',
            },
          },
        },
      },
    },
    MuiDialog: {
      styleOverrides: {
        paper: {
          backgroundColor: 'rgba(30, 30, 30, 0.9)',
          backdropFilter: 'blur(10px)',
          border: '1px solid rgba(255, 255, 255, 0.18)',
          borderRadius: 16,
        },
      },
    },
  },
});

export default theme;
