import { useEffect, useState } from 'react';
import { Alert, Box, Button, Chip, Container, Paper, Stack, TextField, Typography } from '@mui/material';
import Header from './Header';
import Footer from './Footer';
import { apiGet, apiPost } from '../../services/apiClient';
import type { HealthResponse, ReviewResponse } from '../../types/review';

const SYNTHETIC_PATIENT_ID = 'synthetic-patient-001';

export default function AppLayout() {
  const [token, setToken] = useState('');
  const [patientId, setPatientId] = useState(SYNTHETIC_PATIENT_ID);
  const [question, setQuestion] = useState('Review the available patient context and identify any medication-safety information requiring clinician attention.');
  const [medications, setMedications] = useState('');
  const [decisionReason, setDecisionReason] = useState('');
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [review, setReview] = useState<ReviewResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    apiGet<HealthResponse>('/health').then(setHealth).catch((e: Error) => setError(e.message));
  }, []);

  const createReview = async () => {
    setBusy(true); setError(''); setReview(null);
    try {
      const proposed_medications = medications.split(/[\n,]+/).map(x => x.trim()).filter(Boolean);
      const result = await apiPost<ReviewResponse>('/v1/reviews', {
        patient_id: patientId.trim(),
        clinical_question: question.trim(),
        proposed_medications,
      }, token.trim());
      setReview(result);
    } catch (e) { setError(e instanceof Error ? e.message : 'Unable to create review.'); }
    finally { setBusy(false); }
  };

  const decide = async (decision: 'APPROVED' | 'REJECTED') => {
    if (!review) return;
    setBusy(true); setError('');
    try {
      const result = await apiPost<ReviewResponse>(`/v1/reviews/${review.review_id}/decision`, {
        decision, reason: decisionReason.trim(),
      }, token.trim());
      setReview(result);
    } catch (e) { setError(e instanceof Error ? e.message : 'Unable to record decision.'); }
    finally { setBusy(false); }
  };

  return (
    <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Header />
      <Container maxWidth="md" sx={{ flex: 1, py: 4 }}>
        <Stack spacing={3}>
          <Alert severity="warning">
            Development UI only. Use synthetic patient data. A safety-check result of UNKNOWN is not a safe result; this application does not prescribe or write to an EHR.
          </Alert>
          <Paper sx={{ p: 3 }}>
            <Stack spacing={2}>
              <Typography variant="h6">Service readiness</Typography>
              {health ? <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
                <Chip label={`API: ${health.status}`} color="success" />
                <Chip label={`FHIR: ${health.fhir_mode}`} />
                <Chip label={`DDI provider: ${health.ddi_configured ? 'configured' : 'not configured'}`} color={health.ddi_configured ? 'success' : 'warning'} />
                <Chip label={`Authentication: ${health.auth_mode}`} />
              </Stack> : <Typography color="text.secondary">Checking API configuration…</Typography>}
              <Typography variant="caption" color="text.secondary">Readiness reports configuration only; it does not validate a live EHR, DDI provider, or identity service.</Typography>
            </Stack>
          </Paper>
          <Paper sx={{ p: 3 }}>
            <Stack spacing={2}>
              <Typography variant="h6">Create clinical review</Typography>
              <TextField label="Clinician bearer token" value={token} onChange={e => setToken(e.target.value)} type="password" fullWidth required helperText="Create with clinician A's token, then replace it with clinician B's token before recording the decision." />
              <TextField label="Patient ID" value={patientId} onChange={e => setPatientId(e.target.value)} fullWidth helperText="Local synthetic mode supports only synthetic-patient-001." />
              <TextField label="Clinical question" value={question} onChange={e => setQuestion(e.target.value)} multiline minRows={3} fullWidth />
              <TextField label="Proposed medication RxNorm URNs (optional)" value={medications} onChange={e => setMedications(e.target.value)} multiline minRows={2} fullWidth placeholder="urn:rxnorm:..." helperText="Enter only confirmed RxNorm identifiers, one per line. Do not enter free-text drug names." />
              <Button variant="contained" onClick={createReview} disabled={busy || !token.trim() || !patientId.trim() || question.trim().length < 5}>Create review</Button>
            </Stack>
          </Paper>
          {error && <Alert severity="error" onClose={() => setError('')}>{error}</Alert>}
          {review && <Paper sx={{ p: 3 }}>
            <Stack spacing={2}>
              <Stack direction="row" justifyContent="space-between" alignItems="center" flexWrap="wrap" gap={1}>
                <Typography variant="h6">Clinical review</Typography>
                <Chip label={review.status} color={review.status === 'APPROVED' ? 'success' : review.status === 'REJECTED' ? 'error' : 'warning'} />
              </Stack>
              <Typography variant="caption" sx={{ overflowWrap: 'anywhere' }}>Review ID: {review.review_id}</Typography>
              <Typography variant="subtitle1" fontWeight={700}>Evidence summary</Typography>
              <Typography whiteSpace="pre-wrap">{review.evidence_summary}</Typography>
              <Typography variant="subtitle1" fontWeight={700}>Safety checks</Typography>
              {review.safety_checks.map((check, index) => <Box key={`${check.check_name}-${index}`} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 2, p: 2 }}>
                <Stack direction="row" justifyContent="space-between" gap={1}>
                  <Typography fontWeight={700}>{check.check_name}</Typography>
                  <Chip size="small" label={check.status} color={check.status === 'PASS' ? 'success' : check.status === 'FLAG' ? 'error' : 'warning'} />
                </Stack>
                <Typography variant="body2" sx={{ mt: 1 }}>{check.explanation}</Typography>
              </Box>)}
              <Typography variant="subtitle1" fontWeight={700}>Scribe draft</Typography>
              <Typography whiteSpace="pre-wrap">{review.scribe_note}</Typography>
              {review.status === 'PENDING_CLINICIAN_APPROVAL' && <>
                <Alert severity="info">Independent clinician decision required. The clinician who created this review cannot approve or reject it.</Alert>
                <TextField label="Decision rationale (minimum 10 characters)" value={decisionReason} onChange={e => setDecisionReason(e.target.value)} multiline minRows={2} fullWidth />
                <Stack direction="row" spacing={2}>
                  <Button color="success" variant="contained" disabled={busy || decisionReason.trim().length < 10} onClick={() => decide('APPROVED')}>Approve</Button>
                  <Button color="error" variant="outlined" disabled={busy || decisionReason.trim().length < 10} onClick={() => decide('REJECTED')}>Reject</Button>
                </Stack>
              </>}
              {review.decision_reason && <Alert severity="info">Decision rationale: {review.decision_reason}</Alert>}
            </Stack>
          </Paper>}
        </Stack>
      </Container>
      <Footer />
    </Box>
  );
}