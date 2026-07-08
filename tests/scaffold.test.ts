import { describe, expect, it } from 'vitest';
import { existsSync } from 'node:fs';

const requiredPaths = [
  'apps/game',
  'apps/admin',
  'services/api',
  'services/worker',
  'packages/contracts',
  'packages/rule-fixtures',
  'README.md',
  '.editorconfig',
  'eslint.config.js',
  'pyproject.toml',
  'vitest.config.ts',
];

describe('Task 1.1 scaffold', () => {
  it.each(requiredPaths)('keeps %s in place', (path) => {
    expect(existsSync(path)).toBe(true);
  });
});
