import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { afterEach, describe, expect, it, vi } from 'vitest';

const require = createRequire(import.meta.url);
const { listMigrations, validateMigrationBookkeeping, runMigrationsWithClient, startAfterMigrations } = require('../../server/migrationRunner.js');
const temporaryDirectories = [];

function migrationDirectory(files) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'ccm-migration-test-'));
  temporaryDirectories.push(directory);
  for (const [name, contents] of Object.entries(files)) fs.writeFileSync(path.join(directory, name), contents);
  return directory;
}

function fakeClient({ applicationObjects = 0 } = {}) {
  const queries = [];
  const applied = [];
  const tables = [];
  let pendingApplied = [];
  let pendingTables = [];
  return {
    queries,
    applied,
    tables,
    async query(sql, values = []) {
      const statement = String(sql).trim();
      queries.push(statement);
      if (/^BEGIN$/i.test(statement)) { pendingApplied = []; pendingTables = []; return { rows: [] }; }
      if (/^COMMIT$/i.test(statement)) {
        applied.push(...pendingApplied); tables.push(...pendingTables);
        pendingApplied = []; pendingTables = []; return { rows: [] };
      }
      if (/^ROLLBACK$/i.test(statement)) { pendingApplied = []; pendingTables = []; return { rows: [] }; }
      if (/pg_advisory_(lock|unlock)/i.test(statement)) return { rows: [{ ok: true }] };
      if (/CREATE TABLE IF NOT EXISTS public\.schema_migrations/i.test(statement)) return { rows: [] };
      if (/SELECT version,name FROM public\.schema_migrations/i.test(statement)) {
        return { rows: [...applied].sort((a, b) => a.version.localeCompare(b.version)) };
      }
      if (/SELECT count\(\*\)::int AS count FROM pg_class/i.test(statement)) return { rows: [{ count: applicationObjects }] };
      if (/FAIL_MIGRATION/.test(statement)) {
        if (/CREATE TABLE migration_should_rollback/i.test(statement)) pendingTables.push('migration_should_rollback');
        throw new Error('fixture migration failure');
      }
      if (/CREATE TABLE migration_marker/i.test(statement)) pendingTables.push('migration_marker');
      if (/INSERT INTO public\.schema_migrations/i.test(statement)) {
        pendingApplied.push({ version: values[0], name: values[1] });
      }
      return { rows: [] };
    },
  };
}

afterEach(() => {
  for (const directory of temporaryDirectories.splice(0)) fs.rmSync(directory, { recursive: true, force: true });
});

describe('migration runner', () => {
  it('R-082 does not begin listening when migration startup fails', async () => {
    const listen = vi.fn();
    await expect(startAfterMigrations(
      async () => { throw new Error('migration blocked startup'); },
      listen,
    )).rejects.toThrow('migration blocked startup');
    expect(listen).not.toHaveBeenCalled();
  });

  it('R-082 sorts numbered SQL files and rejects malformed names or sequence gaps', () => {
    const directory = migrationDirectory({
      '0001_baseline.sql': 'SELECT 1;',
      '0002_add_example.sql': 'SELECT 2;',
    });
    expect(listMigrations(directory).map((migration) => migration.version)).toEqual(['0001', '0002']);
    fs.writeFileSync(path.join(directory, '0004_gap.sql'), 'SELECT 4;');
    expect(() => listMigrations(directory)).toThrow(/gap/);
    fs.writeFileSync(path.join(directory, 'oops.sql'), 'SELECT 0;');
    expect(() => listMigrations(directory)).toThrow(/Invalid migration filename/);
  });

  it('R-082 rejects uppercase SQL candidates and duplicate migration numbers', () => {
    const directory = migrationDirectory({ '0001_baseline.sql': 'SELECT 1;' });
    fs.writeFileSync(path.join(directory, '0002_add.SQL'), 'SELECT 2;');
    expect(() => listMigrations(directory)).toThrow(/Invalid migration filename/);
    fs.rmSync(path.join(directory, '0002_add.SQL'));
    fs.writeFileSync(path.join(directory, '0002_bad__name.sql'), 'SELECT 2;');
    expect(() => listMigrations(directory)).toThrow(/Invalid migration filename/);
    fs.rmSync(path.join(directory, '0002_bad__name.sql'));
    fs.writeFileSync(path.join(directory, '0001_other.sql'), 'SELECT 2;');
    expect(() => listMigrations(directory)).toThrow(/Duplicate migration version/);
  });

  it('R-082 rejects incompatible migration bookkeeping before trusting its rows', async () => {
    const client = {
      async query(sql) {
        if (/SELECT c\.relkind/.test(sql)) return { rowCount: 1, rows: [{ relkind: 'r' }] };
        if (/SELECT a\.attname/.test(sql)) return { rows: [
          { attname: 'version', type: 'text', attnotnull: true, default_expr: null },
          { attname: 'name', type: 'text', attnotnull: true, default_expr: null },
          { attname: 'applied_at', type: 'timestamp with time zone', attnotnull: true, default_expr: 'now()' },
        ] };
        if (/SELECT array_to_json/.test(sql)) return { rows: [{ columns: ['version'] }] };
        if (/SELECT count\(\*\)::int AS count FROM pg_constraint/.test(sql)) return { rows: [{ count: 1 }] };
        throw new Error('unexpected bookkeeping query');
      },
    };
    await expect(validateMigrationBookkeeping(client)).rejects.toThrow(/incompatible structure/);
  });

  it('R-082 locks, applies pending files in separate transactions, and skips applied files on repeat', async () => {
    const directory = migrationDirectory({
      '0001_baseline.sql': 'CREATE TABLE migration_marker; ',
      '0002_example.sql': 'SELECT 2;',
    });
    const client = fakeClient();
    await runMigrationsWithClient(client, { migrationsDir: directory });
    const commitCount = client.queries.filter((query) => query === 'COMMIT').length;
    expect(client.applied.map((row) => row.version)).toEqual(['0001', '0002']);
    expect(client.tables).toEqual(['migration_marker']);
    await runMigrationsWithClient(client, { migrationsDir: directory });
    expect(client.queries.filter((query) => query === 'COMMIT')).toHaveLength(commitCount + 1); // bookkeeping table transaction only
    expect(client.applied.map((row) => row.version)).toEqual(['0001', '0002']);
    expect(client.queries.filter((query) => /pg_advisory_unlock/.test(query))).toHaveLength(2);
  });

  it('R-082 refuses an unrecorded database that already holds application tables', async () => {
    const directory = migrationDirectory({
      '0001_baseline.sql': 'CREATE TABLE migration_marker; ',
      '0002_add_example.sql': 'SELECT 2;',
    });
    const client = fakeClient({ applicationObjects: 3 });
    await expect(runMigrationsWithClient(client, { migrationsDir: directory }))
      .rejects.toThrow(/has application tables but no recorded migrations/);
    expect(client.applied).toEqual([]);
    expect(client.tables).toEqual([]);
    expect(client.queries.filter((query) => /pg_advisory_unlock/.test(query))).toHaveLength(1);
  });

  it.each([
    ['a version no file defines', [{ version: '0003', name: 'extra' }], /records unknown migration 0003/],
    ['a file name that differs from the file', [{ version: '0001', name: 'renamed' }], /name does not match version 0001/],
    ['a gap before the newest recorded version', [{ version: '0002', name: 'example' }], /not a prefix/],
  ])('R-123 refuses a database that records %s', async (_case, recorded, message) => {
    const directory = migrationDirectory({
      '0001_baseline.sql': 'SELECT 1;',
      '0002_example.sql': 'SELECT 2;',
    });
    const client = fakeClient();
    client.applied.push(...recorded);
    await expect(runMigrationsWithClient(client, { migrationsDir: directory })).rejects.toThrow(message);
    expect(client.applied).toEqual(recorded);
  });

  it('R-082 rolls back a failed migration without recording its version', async () => {
    const directory = migrationDirectory({
      '0001_baseline.sql': 'SELECT 1;',
      '0002_failing.sql': 'CREATE TABLE migration_should_rollback; SELECT FAIL_MIGRATION;',
    });
    const client = fakeClient();
    await expect(runMigrationsWithClient(client, { migrationsDir: directory })).rejects.toThrow('fixture migration failure');
    expect(client.applied.map((row) => row.version)).toEqual(['0001']);
    expect(client.tables).not.toContain('migration_should_rollback');
    expect(client.queries).toContain('ROLLBACK');
    expect(client.queries.filter((query) => /pg_advisory_unlock/.test(query))).toHaveLength(1);
  });
});
