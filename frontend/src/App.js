import React from 'react';
import { Container, Box } from '@mui/material';
import HomePage from './pages/HomePage';
import './App.css';

function App() {
  return (
    <Box sx={{ backgroundColor: 'background.default', minHeight: '100vh' }}>
      <div className="wave-container" />
      <div className="content-wrapper">
        <Container maxWidth="md" sx={{ py: 5 }}>
          <HomePage />
        </Container>
      </div>
    </Box>
  );
}

export default App;
