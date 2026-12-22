import { Box, Typography } from '@mui/material';
export default function Footer() {
  return <Box component="footer" sx={{ mt: 'auto', py: 2, px: 3, background: '#004d40', color: 'white', textAlign: 'center' }}>
    <Typography variant="body2">Engineering prototype — not validated for patient care.</Typography>
  </Box>;
}