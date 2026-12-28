// Neutral stub for leftover WordPress REST/XML-RPC probes on this static
// mirror. Age Gate keeps its dedicated /api/age-gate-check handler.
export default function handler(_req, res) {
  res.setHeader('Cache-Control', 'public, max-age=3600');
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.status(200).json({});
}
