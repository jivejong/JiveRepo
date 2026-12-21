/*
 * ExportView — choose songs and download them as one Word file (R-137).
 * Online only. The server picks the songs (server/exportSelection.js).
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowLeft } from '../components/Icons';
import * as api from '../lib/api';

const KINDS = [
  { kind: 'genre', label: 'Genres' },
  { kind: 'artist', label: 'Artists' },
  { kind: 'vibe', label: 'Vibes' },
  { kind: 'setlist', label: 'Setlists' },
];
const labelOf = kind => KINDS.find(item => item.kind === kind).label;

const collator = new Intl.Collator(undefined, { sensitivity: 'base', numeric: true });
const named = names => [...new Set(names)].sort(collator.compare).map(name => ({ value: name, label: name }));

async function loadChoices() {
  await api.health();
  const [definitions, library, setlists] = await Promise.all([
    api.tagDefinitions.all(), api.songs.list(), api.setlists.all(),
  ]);
  return {
    genre: named(definitions.genres.map(genre => genre.name)),
    artist: named(library.songs.map(song => song.artist)),
    vibe: named(definitions.vibes.map(vibe => vibe.name)),
    setlist: setlists.map(setlist => ({ value: setlist.id, label: setlist.name })),
  };
}

function saveFile({ blob, filename }) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 0);
}

function ValueList({ title, label, options, selected, onChange }) {
  const [search, setSearch] = useState('');
  const term = search.trim().toLocaleLowerCase();
  const shown = options.filter(option => option.label.toLocaleLowerCase().includes(term));
  const toggle = value => onChange(selected.includes(value)
    ? selected.filter(item => item !== value)
    : [...selected, value]);

  return (
    <fieldset className="export-values">
      <legend className="form-label">{title} ({selected.length} selected)</legend>
      <input
        className="form-input"
        type="search"
        aria-label={`Search ${title.toLowerCase()}`}
        placeholder={`Search ${label.toLowerCase()}…`}
        value={search}
        onChange={event => setSearch(event.target.value)}
      />
      <div className="export-value-list">
        {shown.map(option => (
          <label className="export-choice" key={option.value}>
            <input type="checkbox" checked={selected.includes(option.value)} onChange={() => toggle(option.value)} />
            <span>{option.label}</span>
          </label>
        ))}
        {!shown.length && (
          <p className="form-help">{options.length ? 'No matches.' : `There are no ${label.toLowerCase()} yet.`}</p>
        )}
      </div>
    </fieldset>
  );
}

export default function ExportView({ online, pendingCount, onBack }) {
  const [choices, setChoices] = useState(null);
  const [unreachable, setUnreachable] = useState(false);
  const [kind, setKind] = useState('all');
  const [values, setValues] = useState([]);
  const [filterKind, setFilterKind] = useState('');
  const [filterValues, setFilterValues] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState('');
  const loadSequence = useRef(0);

  const load = useCallback(async () => {
    const sequence = ++loadSequence.current;
    try {
      const next = await loadChoices();
      if (sequence !== loadSequence.current) return;
      setChoices(next);
      setUnreachable(false);
    } catch {
      if (sequence === loadSequence.current) setUnreachable(true);
    }
  }, []);

  useEffect(() => {
    if (online) load();
    return () => { loadSequence.current += 1; };
  }, [online, load]);

  // Any change of selection makes the last message out of date.
  const change = setter => value => {
    setter(value);
    setError('');
    setSaved('');
  };

  const chooseKind = change(next => {
    setKind(next);
    setValues([]);
    setFilterKind('');
    setFilterValues([]);
  });

  const chooseFilterKind = change(next => {
    setFilterKind(next);
    setFilterValues([]);
  });

  const complete = kind === 'all' || (values.length > 0 && (!filterKind || filterValues.length > 0));
  const ready = online && choices !== null && !unreachable;

  const download = async () => {
    setBusy(true);
    setError('');
    setSaved('');
    const filter = filterKind ? { kind: filterKind, values: filterValues } : undefined;
    try {
      const file = await api.exportWord(kind === 'all' ? { kind } : { kind, values, filter });
      saveFile(file);
      setSaved(file.filename);
    } catch (reason) {
      if (reason.name === 'TimeoutError') setError('The server did not answer in time. Try a smaller selection.');
      else if (reason.status) setError(reason.message);
      else setUnreachable(true);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="screen">
      <div className="topbar">
        <button className="icon-btn" onClick={onBack} aria-label="Back to Settings"><ArrowLeft size={20} /></button>
        <div className="topbar-title">Export to Word</div>
      </div>

      <div className="export-content">
        <fieldset>
          <legend className="form-label">What to export</legend>
          {[{ kind: 'all', label: 'Entire library' }, ...KINDS].map(item => (
            <label className="export-choice" key={item.kind}>
              <input type="radio" name="export-kind" checked={kind === item.kind} onChange={() => chooseKind(item.kind)} />
              <span>{item.label}</span>
            </label>
          ))}
        </fieldset>

        {kind !== 'all' && choices && (
          <>
            <ValueList
              key={kind}
              title={labelOf(kind)}
              label={labelOf(kind)}
              options={choices[kind]}
              selected={values}
              onChange={change(setValues)}
            />
            <div className="form-group">
              <label className="form-label" htmlFor="export-filter">Only songs that are also in</label>
              <select id="export-filter" value={filterKind} onChange={event => chooseFilterKind(event.target.value)}>
                <option value="">No filter</option>
                {KINDS.filter(item => item.kind !== kind).map(item => (
                  <option key={item.kind} value={item.kind}>{item.label}</option>
                ))}
              </select>
            </div>
            {filterKind && (
              <ValueList
                key={`filter-${filterKind}`}
                title={`Filter ${labelOf(filterKind).toLowerCase()}`}
                label={labelOf(filterKind)}
                options={choices[filterKind]}
                selected={filterValues}
                onChange={change(setFilterValues)}
              />
            )}
          </>
        )}

        {!online && <p role="status">This device is offline. Exporting needs a connection.</p>}
        {online && unreachable && (
          <>
            <p role="status">Could not reach the server. Exporting needs a working connection.</p>
            <button className="btn btn-ghost btn-full form-group" onClick={load}>Try again</button>
          </>
        )}
        {pendingCount > 0 && (
          <p role="status">
            {pendingCount === 1
              ? '1 change is waiting to sync and is not in the file.'
              : `${pendingCount} changes are waiting to sync and are not in the file.`}
          </p>
        )}
        {error && <p role="alert" className="form-error">{error}</p>}
        {saved && <p role="status">Downloaded {saved}</p>}

        <button className="btn btn-primary btn-full" onClick={download} disabled={!ready || !complete || busy}>
          {busy ? 'Preparing…' : 'Download Word file'}
        </button>
      </div>
    </div>
  );
}
