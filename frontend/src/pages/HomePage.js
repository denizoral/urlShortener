import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  CircularProgress,
  Alert,
  Card,
  CardContent,
  Grid,
  InputAdornment,
  Fade,
} from '@mui/material';
import { Link as LinkIcon, BarChart, Security, Speed } from '@mui/icons-material';
import { urlService } from '../services/api';
import ResultCard from '../components/ResultCard';

const HomePage = () => {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!url) {
      setError('Please enter a URL to shorten.');
      return;
    }
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await urlService.shortenUrl(url);
      if (response.success) {
        setResult(response);
      } else {
        setError(response.message || 'An unknown error occurred.');
      }
    } catch (err) {
      setError(err.message || 'Failed to connect to the server.');
    } finally {
      setLoading(false);
    }
  };

  const Feature = ({ icon, title, description }) => (
    <Box textAlign="center">
      <Box color="primary.main" mb={2} display="flex" justifyContent="center">
        {icon}
      </Box>
      <Typography variant="h6" gutterBottom>{title}</Typography>
      <Typography variant="body2" color="text.secondary">{description}</Typography>
    </Box>
  );

  return (
    <Box>
      {/* Header */}
      <Box textAlign="center" mb={5}>
        <Typography variant="h4" component="h1" gutterBottom>
          The simple, powerful URL Shortener
        </Typography>
        <Typography variant="h6" color="text.secondary" fontWeight="400">
          Create clean, memorable links. Perfect for sharing.
        </Typography>
      </Box>

      {/* Main Input Card */}
      <Card sx={{ p: { xs: 2, sm: 3 } }}>
        <CardContent>
          <Box component="form" onSubmit={handleSubmit} noValidate>
            <TextField
              fullWidth
              label="Paste your long URL here"
              variant="outlined"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <LinkIcon />
                  </InputAdornment>
                ),
              }}
            />
            <Button
              type="submit"
              fullWidth
              variant="contained"
              size="large"
              disabled={loading}
              sx={{ mt: 2, py: 1.5, fontWeight: 'bold' }}
            >
              {loading ? <CircularProgress size={24} color="inherit" /> : 'Shorten URL'}
            </Button>
          </Box>
          {error && <Alert severity="error" sx={{ mt: 2 }}>{error}</Alert>}
        </CardContent>
      </Card>

      {/* Result */}
      <Fade in={!!result}>
        <Box sx={{ mt: 3 }}>
          {result && <ResultCard data={result} />}
        </Box>
      </Fade>

      {/* Features Section */}
      <Box sx={{ mt: 8 }}>
        <Grid container spacing={5} justifyContent="center">
          <Grid item xs={12} sm={4}>
            <Feature
              icon={<Speed fontSize="large" />}
              title="Fast & Easy"
              description="Quickly transform long URLs into neat, shareable links in seconds."
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <Feature
              icon={<BarChart fontSize="large" />}
              title="Track Clicks"
              description="Gain insights into your link's performance with our built-in click counter."
            />
          </Grid>
          <Grid item xs={12} sm={4}>
            <Feature
              icon={<Security fontSize="large" />}
              title="Secure & Reliable"
              description="Our service ensures your links are safe, private, and always available."
            />
          </Grid>
        </Grid>
      </Box>
    </Box>
  );
};

export default HomePage;