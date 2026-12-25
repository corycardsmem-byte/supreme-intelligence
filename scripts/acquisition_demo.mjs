import { defineIntent, compileIntent } from '@supreme-intelligence/core';
import { EpistemicMesh, NODE_TYPES, EDGE_TYPES, canonicalHash } from '@supreme-intelligence/epistemic-mesh';

const intent = defineIntent({
  objective: 'Demonstrate acquisition diligence evidence',
  requiredEvidence: ['source', 'tests', 'commit'],
  causalBoundary: 'Ø',
  verificationRequirements: ['cra-symbolic-1.0']
});
const plan = compileIntent(intent);
const mesh = new EpistemicMesh();
const proposition = mesh.createNode(NODE_TYPES.PROPOSITION, {
  statement: 'The staged candidate is reproducible',
  sourceReferences: ['signed commit', 'test report']
});
const evidence = mesh.createNode(NODE_TYPES.EVIDENCE, {
  evidenceType: 'local-test',
  payloadReference: 'workspace-test-report',
  citation: { status: 'pending-independent-review' }
});
mesh.createEdge(evidence.id, EDGE_TYPES.SUPPORTS, proposition.id);

console.log(JSON.stringify({
  demo: 'Supreme acquisition readiness',
  buyoutReady: false,
  intentHash: intent.contentHash,
  planHash: plan.contentHash,
  evidenceHash: canonicalHash({ evidence: evidence.id, proposition: proposition.id }),
  meshNodes: mesh.snapshot().nodes.length,
  meshEdges: mesh.snapshot().edges.length
}, null, 2));
