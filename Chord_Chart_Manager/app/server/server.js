/*
 * server.js — Express API + static host for the chord app.
 *
 * In production, serves the built React/Vite PWA from ../dist and exposes the
 * JSON API from the same origin. Transposition remains a client concern so it
 * works offline; the server persists preferred key/capo and editable chart
 * source when the user saves or synchronizes.
 */
const path = require("path");
const fs = require("fs");
const express = require("express");
const db = require("./db");
const dbx = require("./db_ext");
const { applySetlistMutation } = require("./setlistMutations");
const { buildExportDocx, buildSetlistDocx } = require("./exportDocx");
const { parseExportRequest, setlistIds, pickExport } = require("./exportSelection");

const app = express();
app.use(express.json({ limit: "2mb" }));

// Serve the built React app (dist/) in production; fall back to public/ if a
// build hasn't been produced yet (e.g. running the API alone in dev).
const distDir = path.join(__dirname, "..", "dist");
const PUBLIC_DIR = fs.existsSync(distDir) ? distDir : path.join(__dirname, "..", "public");
app.use(express.static(PUBLIC_DIR));

// --- API ---------------------------------------------------------------

// Liveness+readiness in one: 200 only if the DB answers. Used by the
// container HEALTHCHECK and any uptime monitor.
app.get("/healthz", async (_req, res) => {
  try {
    await db.pool.query("SELECT 1");
    res.json({ status: "ok" });
  } catch {
    res.status(503).json({ status: "db_unavailable" });
  }
});
app.get("/api/tags", async (_req, res, next) => {
  try { res.json(await dbx.getTags()); } catch (e) { next(e); }
});

// Shared Genre/Vibe definition management is online-only: these operations
// can affect multiple songs and have no existing offline queue contract.
app.get("/api/tag-definitions", async (_req, res, next) => {
  try { res.json(await dbx.listManagedTagDefinitions()); } catch (e) { next(e); }
});
app.post("/api/tag-definitions", async (req, res, next) => {
  try { res.status(201).json(await dbx.createTagDefinition(req.body?.category, req.body?.name)); }
  catch (e) { next(e); }
});
app.put("/api/tag-definitions/:category/:id", async (req, res, next) => {
  try {
    res.json(await dbx.mutateTagDefinition(req.params.category, Number(req.params.id), { name: req.body?.name }));
  } catch (e) { next(e); }
});
app.delete("/api/tag-definitions/:category/:id", async (req, res, next) => {
  try {
    res.json(await dbx.mutateTagDefinition(req.params.category, Number(req.params.id), req.body || {}));
  } catch (e) { next(e); }
});

app.get("/api/stats", async (_req, res, next) => {
  try { res.json(await dbx.getStats()); } catch (e) { next(e); }
});

// Full library for offline sync. Map songs to the app's field names so the
// offline copy renders identically to online responses.
app.get("/api/export", async (_req, res, next) => {
  try {
    const data = await db.exportAll();
    data.songs = (data.songs || []).map(dbx.mapSongOut);
    res.json(data);
  } catch (e) { next(e); }
});

// The setlists with these ids, in the order the app lists them.
async function loadSetlists(ids) {
  if (!ids.length) return [];
  const listed = (await dbx.listSetlists()).filter((setlist) => ids.includes(setlist.id));
  if (listed.length !== new Set(ids).size) {
    throw Object.assign(new Error("Setlist not found"), { status: 404 });
  }
  return (await Promise.all(listed.map((setlist) => dbx.getSetlist(setlist.id)))).filter(Boolean);
}

// The owner's export: a selection of songs as one Word file (R-135 to R-137).
app.post("/api/export/docx", async (req, res, next) => {
  try {
    const request = parseExportRequest(req.body);
    const songs = (await db.exportAll()).songs.map(dbx.mapSongOut);
    const picked = pickExport(request, songs, await loadSetlists(setlistIds(request)));
    const file = picked.setlists
      ? await buildSetlistDocx(picked.setlists)
      : await buildExportDocx(picked.songs);
    res.attachment(`chord-charts-${new Date().toISOString().slice(0, 10)}.docx`).send(file);
  } catch (e) { next(e); }
});

// Every song for the list view (no chart_content); the client filters locally.
app.get("/api/songs", async (_req, res, next) => {
  try { res.json({ songs: (await db.listSongs()).map(dbx.mapSongOut) }); } catch (e) { next(e); }
});

app.get("/api/songs/:id", async (req, res, next) => {
  try {
    const song = await dbx.getSongFull(parseInt(req.params.id, 10));
    if (!song) return res.status(404).json({ error: "Song not found" });
    res.json(song);
  } catch (e) { next(e); }
});

app.post("/api/songs", async (req, res, next) => {
  try { res.status(201).json(await dbx.createSong(req.body || {}, (req.body || {}).operation_id || null)); }
  catch (e) { next(e); }
});

app.put("/api/songs/:id", async (req, res, next) => {
  try {
    const { operation_id: operationId, ...patch } = req.body || {};
    const song = await dbx.updateSongFull(parseInt(req.params.id, 10), patch, operationId);
    if (!song) return res.status(404).json({ error: "Song not found" });
    if (song._operation_replayed) res.set("X-Operation-Replayed", "true");
    res.json(song);
  } catch (e) { next(e); }
});

app.delete("/api/songs/:id", async (req, res, next) => {
  try {
    res.json(await dbx.deleteSong(
      parseInt(req.params.id, 10),
      (req.body || {}).base_updated_at ?? null,
    ));
  }
  catch (e) { next(e); }
});

// --- setlists ---
app.post("/api/setlists/mutations", async (req, res, next) => {
  try { res.json(await applySetlistMutation(req.body)); } catch (e) { next(e); }
});
app.get("/api/setlists", async (_req, res, next) => {
  try { res.json(await dbx.listSetlists()); } catch (e) { next(e); }
});
app.get("/api/setlists/:id", async (req, res, next) => {
  try {
    const sl = await dbx.getSetlist(parseInt(req.params.id, 10));
    if (!sl) return res.status(404).json({ error: "Setlist not found" });
    res.json(sl);
  } catch (e) { next(e); }
});

// SPA fallback: any non-API GET returns the app shell (so deep links work).
app.get(/^(?!\/api\/).*/, (_req, res) => {
  res.sendFile(path.join(PUBLIC_DIR, "index.html"));
});

// --- error handler -----------------------------------------------------
app.use((err, _req, res, _next) => {
  console.error(err);
  const status = Number.isInteger(err.status) ? err.status : 500;
  res.status(status).json({
    error: status === 500 ? "Internal error" : err.message,
    ...(status !== 500 && err.code ? { code: err.code } : {}),
    ...(status !== 500 && err.category ? { category: err.category } : {}),
  });
});

const PORT = process.env.PORT || 3000;
if (require.main === module) {
  const { runMigrations } = require("./migrate");
  const { startAfterMigrations } = require("./migrationRunner");
  startAfterMigrations(runMigrations, () => app.listen(PORT, () => {
    console.log(`chord-app listening on :${PORT}`);
  })).catch(async (error) => {
    console.error(`Database migration failed: ${error.message}`);
    await db.pool.end();
    process.exitCode = 1;
  });
}
module.exports = app;
