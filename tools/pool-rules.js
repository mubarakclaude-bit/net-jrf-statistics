/* How many questions of each format a 20-item mastery pool must hold. The floor depends on the subject.
 *
 * A subject whose catalog entry carries its own format mix (percent of a real paper, `mix` in seed/catalog.json) must test
 * the formats that paper uses: the floor for each format is that share of the pool, rounded down. Physical Education's
 * paper has single, match and order questions and no calculations, so its pools need no numerical items.
 * A subject without a mix (Statistics) keeps the original floors: 4 numerical and 2 multi-statement. */
const DEFAULT = { numeric: 4, multi: 2 };
function formatFloors(catalog, moduleId, size = 20) {
  const mod = (catalog.modules || []).find(m => m.id === moduleId), sub = mod && (catalog.subjects || []).find(s => s.id === mod.subject);
  if (!sub || !sub.mix) return { ...DEFAULT };
  const out = {};
  for (const k of Object.keys(sub.mix)) if (k !== "single" && Math.floor(size * sub.mix[k] / 100) > 0) out[k] = Math.floor(size * sub.mix[k] / 100);
  return out;
}
/* What a pool lacks, as sentences; empty when it meets every floor. */
function formatProblems(catalog, moduleId, items) {
  const n = {}; for (const q of items) n[q.format] = (n[q.format] || 0) + 1;
  return Object.entries(formatFloors(catalog, moduleId)).filter(([k, v]) => (n[k] || 0) < v).map(([k, v]) => "fewer than " + v + " " + k + " items");
}
module.exports = { formatFloors, formatProblems };
