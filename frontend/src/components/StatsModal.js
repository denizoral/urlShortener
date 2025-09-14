import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  CircularProgress,
  Alert,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  IconButton,
  Divider,
  Grid,
} from '@mui/material';
import {
  BarChart as BarChartIcon,
  Link as LinkIcon,
  Today as TodayIcon,
  Close as CloseIcon,
} from '@mui/icons-material';
import { urlService } from '../services/api';

const StatItem = ({ icon, primary, secondary }) => (
  <Grid item xs={12}>
    <ListItem>
      <ListItemIcon sx={{ minWidth: 40 }}>{icon}</ListItemIcon>
      <ListItemText
        primary={primary}
        secondary={secondary}
        primaryTypographyProps={{ variant: 'body1', fontWeight: 'medium' }}
        secondaryTypographyProps={{
          variant: 'body2',
          color: 'text.secondary',
          sx: { wordBreak: 'break-all' },
        }}
      />
    </ListItem>
  </Grid>
);

const StatsModal = ({ open, onClose, shortCode }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (open) {
      const fetchStats = async () => {
        setLoading(true);
        setError('');
        try {
          const data = await urlService.getStats(shortCode);
          setStats(data);
        } catch (err) {
          setError(err.message || 'An unexpected error occurred.');
        } finally {
          setLoading(false);
        }
      };
      fetchStats();
    }
  }, [open, shortCode]);

  return (
    <Dialog open={open} onClose={onClose} fullWidth maxWidth="sm" PaperProps={{ sx: { borderRadius: 2 } }}>
      <DialogTitle>
        <Typography variant="h6" component="span">
          URL Statistics
        </Typography>
        <IconButton
          aria-label="close"
          onClick={onClose}
          sx={{
            position: 'absolute',
            right: 8,
            top: 8,
            color: (theme) => theme.palette.grey[500],
          }}
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>
      <DialogContent dividers>
        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}>
            <CircularProgress />
          </Box>
        )}
        {error && <Alert severity="error" sx={{ my: 2 }}>{error}</Alert>}
        {stats && (
          <List sx={{ p: 0 }}>
            <Grid container spacing={1}>
              <StatItem
                icon={<BarChartIcon color="primary" />}
                primary="Total Clicks"
                secondary={stats.clicks}
              />
              <Divider variant="inset" component="li" sx={{ width: '100%', ml: 'auto' }} />
              <StatItem
                icon={<LinkIcon color="primary" />}
                primary="Original URL"
                secondary={stats.original_url}
              />
              <Divider variant="inset" component="li" sx={{ width: '100%', ml: 'auto' }} />
              <StatItem
                icon={<TodayIcon color="primary" />}
                primary="Created On"
                secondary={new Date(stats.created_at).toLocaleString()}
              />
            </Grid>
          </List>
        )}
      </DialogContent>
      <DialogActions sx={{ p: 2 }}>
        <Button onClick={onClose} variant="outlined">
          Close
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default StatsModal;