import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const root = path.resolve(__dirname, '../../../');

test('router defines authenticated and public routes expected by phase 5', () => {
  const source = fs.readFileSync(path.join(root, 'frontend/src/app/router.jsx'), 'utf-8');

  for (const route of [
    'path="/login"',
    'path="/register"',
    'path="/onboarding"',
    'path="/dashboard"',
    'path="/upload"',
    'path="/camera"',
    'path="/history"',
    'path="/history/:analysisId"',
    'path="/profile"',
  ]) {
    assert.ok(source.includes(route), `expected route contract to include ${route}`);
  }
});
