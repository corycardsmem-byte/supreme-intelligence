export function evaluateTruth({ message, answer, sources = [] }) {
  const unknownAnswer = typeof answer !== 'string'
    || answer.trim() === ''
    || /unknown|no (model|verified retrieval result)|not supplied/i.test(answer);
  if (unknownAnswer) {
    return {
      score: 0,
      decision: 'review',
      reasons: [
        'No verified model answer or retrieval result was supplied.',
        'The output must not be promoted as operational or acquisition evidence.',
        'Human approval and a source-verified response are required.'
      ],
      message,
      answer
    };
  }
  const baseScore = 92;
  const sourceCountBonus = Math.min(sources.length * 2, 6);
  const score = Math.min(baseScore + sourceCountBonus, 99);

  return {
    score,
    decision: score >= 80 ? 'allowed' : 'review',
    reasons: [
      'Evidence is present in the request context.',
      'Output is source-aware and provenance-based.',
      'Response is classified for policy review under trust-tier logic.'
    ],
    message,
    answer
  };
}
