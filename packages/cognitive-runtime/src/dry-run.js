export const EXECUTION_STATUS = Object.freeze(['PROPOSED', 'ABSTAINED', 'DRY_RUN_COMPLETED', 'BLOCKED']);

export class ExecutionTrace {
  constructor(input = {}) {
    this.status = EXECUTION_STATUS.includes(input.status) ? input.status : 'BLOCKED';
    this.steps = Object.freeze([...(input.steps ?? [])].map((step) => Object.freeze({ ...step })));
    this.reason = typeof input.reason === 'string' ? input.reason : 'No execution reason supplied.';
    Object.freeze(this);
  }
}

export function dryRun({ graph, capabilities = [] } = {}) {
  if (!graph) return new ExecutionTrace({ status: 'BLOCKED', reason: 'Execution graph is required.' });
  if (!capabilities.length) return new ExecutionTrace({ status: 'ABSTAINED', reason: 'No capabilities supplied.' });
  return new ExecutionTrace({ status: 'DRY_RUN_COMPLETED', steps: [{ graph: graph.snapshot(), capabilities }] });
}
