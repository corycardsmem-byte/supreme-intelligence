import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluateTruth } from '../src/index.js';

test('unknown model output never receives an allowed decision', () => {
  const result = evaluateTruth({
    message: 'test',
    answer: 'No model or verified retrieval result was supplied.',
    sources: [{ source: 'corpus', type: 'blog-corpus' }]
  });
  assert.equal(result.decision, 'review');
  assert.equal(result.score, 0);
});

test('source-aware output can receive a policy score', () => {
  const result = evaluateTruth({
    message: 'test',
    answer: 'Verified answer',
    sources: [{ source: 'source-a', type: 'evidence' }]
  });
  assert.equal(result.decision, 'allowed');
  assert.ok(result.score >= 80);
});
