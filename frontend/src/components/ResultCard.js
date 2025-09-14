import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Typography,
  Card,
  CardContent,
  Snackbar,
  Alert,
  Stack,
  Divider,
} from '@mui/material';
import { ContentCopy, BarChart as BarChartIcon } from '@mui/icons-material';
import StatsModal from './StatsModal';

const ResultCard = ({ data }) => {
  const [copied, setCopied] = useState(false);
  const [statsOpen, setStatsOpen] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(data.short_url);
      setCopied(true);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  return (
    <>
      <Card>
        <CardContent sx={{ p: { xs: 2, sm: 3 } }}>
          <Typography variant="h6" gutterBottom>
            Your short link is ready!
          </Typography>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} alignItems="center">
            <TextField
              fullWidth
              variant="filled"
              label="Short URL"
              value={data.short_url}
              InputProps={{ readOnly: true }}
            />
            <Stack direction="row" spacing={1}>
              <Button
                variant="outlined"
                startIcon={<ContentCopy />}
                onClick={handleCopy}
              >
                {copied ? 'Copied' : 'Copy'}
              </Button>
              <Button
                variant="outlined"
                startIcon={<BarChartIcon />}
                onClick={() => setStatsOpen(true)}
              >
                Stats
              </Button>
            </Stack>
          </Stack>
          <Divider sx={{ my: 2 }} />
          <Typography variant="body2" color="text.secondary" sx={{ wordBreak: 'break-all' }}>
            <strong>Original URL:</strong> {data.original_url}
          </Typography>
        </CardContent>
      </Card>

      <Snackbar
        open={copied}
        autoHideDuration={3000}
        onClose={() => setCopied(false)}
      >
        <Alert severity="success" sx={{ width: '100%' }}>Copied to clipboard!</Alert>
      </Snackbar>

      {statsOpen && (
        <StatsModal
          open={statsOpen}
          onClose={() => setStatsOpen(false)}
          shortCode={data.short_code}
        />
      )}
    </>
  );
};

export default ResultCard;