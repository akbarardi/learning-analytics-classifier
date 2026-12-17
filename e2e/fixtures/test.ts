import { test as base, expect } from '@playwright/test';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { cpSync, mkdtempSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { createInterface } from 'node:readline';

export { expect };
export const root = resolve(__dirname, '../..');
type Server = { dir: string; url: string };

export const test = base.extend<{ dir: string }, { server: Server }>({
  server: [async ({}, use, worker) => {
    const baseURL = new URL(process.env.BASE_URL ?? 'http://127.0.0.1:0');
    if (!['127.0.0.1', 'localhost'].includes(baseURL.hostname) || baseURL.protocol !== 'http:'
      || baseURL.pathname !== '/') throw Error('Use a local HTTP origin for the isolated Flask server');
    const port = Number(baseURL.port || 80);
    const dir = mkdtempSync(join(tmpdir(), 'oulad-worker-'));
    const python = process.env.QA_PYTHON ?? join(root, '.venv',
      process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python');
    for (const path of ['webapp', 'common.py', 'results', 'models']) {
      cpSync(join(root, path), join(dir, path), { recursive: true,
        filter: p => !['uploads','__pycache__'].some(d => p.endsWith(d)) });
    }
    const child = spawn(python, ['-B', join(root, 'e2e/helpers/serve.py'), join(root, 'splits'),
      String(port ? port + worker.parallelIndex : 0)], {
      cwd: dir, env: { ...process.env, MPLCONFIGDIR: join(root, 'reports/mpl') },
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    let errors = '';
    child.stderr.on('data', chunk => { errors = (errors + chunk).slice(-3000); });
    const closed = once(child, 'close');
    try {
      const lines = createInterface({ input: child.stdout });
      const [url] = await Promise.race([
        once(lines, 'line'),
        closed.then(() => { throw Error('Flask startup failed: ' + errors); }),
      ]);
      await use({ dir, url });
    } finally {
      child.kill();
      await closed;
      rmSync(dir, { recursive: true, force: true });
    }
  }, { scope: 'worker', timeout: 120_000 }],
  baseURL: async ({ server }, use) => use(server.url),
  dir: [async ({ server }, use) => {
    const models = join(server.dir, 'models');
    const original = new Set(readdirSync(join(root, 'models')));
    try {
      await use(server.dir);
    } finally {
      rmSync(join(server.dir, 'predictions'), { recursive: true, force: true });
      for (const name of readdirSync(models)) {
        if (!original.has(name)) rmSync(join(models, name));
      }
    }
  }, { auto: true }],
});
