export const VALIDATION_RESULT = Object.freeze(['VALID', 'INVALID', 'UNKNOWN']);

export class ValidationRule {
  constructor({ name, evaluate }) {
    if (typeof name !== 'string' || !name.trim()) throw new TypeError('Validation rule name is required.');
    if (typeof evaluate !== 'function') throw new TypeError('Validation rule evaluator is required.');
    this.name = name.trim();
    this.evaluate = evaluate;
  }
}

export class ValidationReport {
  constructor(results = []) {
    this.results = Object.freeze(results.map((item) => Object.freeze({ ...item })));
    this.result = this.results.every((item) => item.valid === true) ? 'VALID'
      : this.results.some((item) => item.valid === false) ? 'INVALID' : 'UNKNOWN';
    Object.freeze(this);
  }
}

export function validate(value, rules = []) {
  const results = rules.map((rule) => {
    let valid;
    try {
      valid = Boolean(rule.evaluate(value));
    } catch {
      valid = false;
    }
    return { name: rule.name, valid };
  });
  return new ValidationReport(results);
}
