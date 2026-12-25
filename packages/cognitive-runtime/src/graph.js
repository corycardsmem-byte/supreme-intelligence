import { canonicalHash } from '@supreme-intelligence/epistemic-mesh';

export const NODE_TYPES = Object.freeze(['INTENT', 'CAPABILITY', 'ACTION', 'EVIDENCE', 'RESULT']);
export const EDGE_TYPES = Object.freeze(['REQUIRES', 'USES', 'PRODUCES', 'VERIFIES']);

export class GraphNode {
  constructor(type, payload = {}) {
    if (!NODE_TYPES.includes(type)) throw new TypeError('Invalid graph node type.');
    this.id = canonicalHash({ type, payload });
    this.type = type;
    this.payload = Object.freeze({ ...payload });
    Object.freeze(this);
  }
}

export class GraphEdge {
  constructor(source, relation, target) {
    if (!(source instanceof GraphNode) || !(target instanceof GraphNode)) throw new TypeError('Graph edge requires nodes.');
    if (!EDGE_TYPES.includes(relation)) throw new TypeError('Invalid graph edge relation.');
    this.source = source.id;
    this.relation = relation;
    this.target = target.id;
    this.id = canonicalHash({ source: this.source, relation, target: this.target });
    Object.freeze(this);
  }
}

export class ExecutionGraph {
  constructor() {
    this.nodes = new Map();
    this.edges = [];
  }
  addNode(node) {
    if (!(node instanceof GraphNode)) throw new TypeError('Invalid graph node.');
    this.nodes.set(node.id, node);
    return node;
  }
  addEdge(edge) {
    if (!(edge instanceof GraphEdge)) throw new TypeError('Invalid graph edge.');
    this.edges.push(edge);
    return edge;
  }
  snapshot() {
    return { nodes: [...this.nodes.values()].map((node) => ({ id: node.id, type: node.type, payload: node.payload })), edges: [...this.edges].map((edge) => ({ id: edge.id, source: edge.source, relation: edge.relation, target: edge.target })) };
  }
}

export function compileGraphFromIR(ir) {
  if (!ir || !ir.hash) throw new TypeError('ExecutionIR is required.');
  const graph = new ExecutionGraph();
  graph.addNode(new GraphNode('INTENT', { irHash: ir.hash, objective: ir.objective }));
  graph.addNode(new GraphNode('ACTION', { status: 'PROPOSED' }));
  return graph;
}
