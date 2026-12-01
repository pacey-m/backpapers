#!/usr/bin/env node
/**
 * Run an Astro command against the synthetic fixtures instead of ../results.
 *
 *   node scripts/with-fixtures.mjs dev      (npm run dev:fixtures)
 *   node scripts/with-fixtures.mjs build    (npm run build:fixtures)
 *
 * It only sets RESULTS_DIR=fixtures/results and forwards the arguments to the local
 * astro CLI, which works the same in PowerShell, cmd and bash (no cross-env needed).
 * Regenerate the fixtures with `npm run fixtures`.
 */
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const astroBin = path.join(site, 'node_modules', 'astro', 'bin', 'astro.mjs');
const result = spawnSync(process.execPath, [astroBin, ...process.argv.slice(2)], {
  cwd: site,
  stdio: 'inherit',
  env: { ...process.env, RESULTS_DIR: path.join(site, 'fixtures', 'results') },
});
process.exit(result.status ?? 1);
