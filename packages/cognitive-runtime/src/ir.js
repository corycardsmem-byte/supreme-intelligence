import { canonicalHash } from '@supreme-intelligence/epistemic-mesh';

export const INTENT_SCHEMA = 'supreme-intent-1';
export const CAPABILITY_SCHEMA = 'supreme-capability-1';
export const AUTHORITY_LEVELS = Object.freeze(['NONE', 'PROPOSE', 'APPROVE', 'EXECUTE']);
export const EVIDENCE_REQUIREMENT_TYPES = Object.freeze(['SOURCE', 'TEST', 'SIGNATURE', 'HUMAN_APPROVAL']);

export class Intent {
  constructor(input = {}) {
    if (typeof input.objective !== 'string' || !input.objective.trim()) throw new TypeError('Intent objective is required.');
    this.schema = INTENT_SCHEMA;
    this.objective = input.objective.trim();
    this.constraints = Object.freeze({ ...(input.constraints ?? {}) });
    this.requiredEvidence = Object.freeze([...(input.requiredEvidence ?? [])].map(String));
    this.hash = canonicalHash({ objective: this.objective, constraints: this.constraints, requiredEvidence: this.requiredEvidence });
    Object.freeze(this);
  }
}

export class Capability {
  constructor(input = {}) {
    if (typeof input.name !== 'string' || !input.name.trim()) throw new TypeError('Capability name is required.');
    this.schema = CAPABILITY_SCHEMA;
    this.name = input.name.trim();
    this.authority = AUTHORITY_LEVELS.includes(input.authority) ? input.authority : 'NONE';
    this.evidenceRequirements = Object.freeze([...(input.evidenceRequirements ?? [])].map(String));
    this.hash = canonicalHash({ name: this.name, authority: this.authority, evidenceRequirements: this.evidenceRequirements });
    Object.freeze(this);
  }
}

export class ExecutionIR {
  constructor({ intent, capabilities = [], authority = 'NONE' }) {
    if (!(intent instanceof Intent)) throw new TypeError('ExecutionIR requires an Intent.');
    if (!AUTHORITY_LEVELS.includes(authority)) throw new TypeError('Invalid authority.');
    this.schema = 'supreme-execution-ir-1';
    this.intentHash = intent.hash;
    this.capabilities = Object.freeze(capabilities.map((capability) => capability instanceof Capability ? capability.hash : String(capability)));
    this.authority = authority;
    this.hash = canonicalHash({ intentHash: this.intentHash, capabilities: this.capabilities, authority });
    Object.freeze(this);
  }
}
