import { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import { Status } from './Status.jsx';
import CandidateProfile, { ProfileToggle } from './CandidateProfile.jsx';
import AddToRequisition from './AddToRequisition.jsx';

/**
 * Stage A's search, kept as a secondary way into the pool now that ranked matches are the primary
 * route. An empty query legitimately returns all 1,182 candidates (~293KB), so the list renders at
 * most RENDER_LIMIT rows and reports the true total.
 */
const RENDER_LIMIT = 50;

export default function CandidateSearch({ openRequisitions, newTitle, onAdd }) {
  const [profileId, setProfileId] = useState(null);
  const [query, setQuery] = useState('');
  const [submitted, setSubmitted] = useState('');
  const [results, setResults] = useState([]);
  const [state, setState] = useState('loading');
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    setState('loading');
    setError(null);
    api
      .searchCandidates(submitted, controller.signal)
      .then((data) => {
        setResults(data);
        setState(data.length === 0 ? 'empty' : 'ready');
      })
      .catch((cause) => {
        if (cause.name === 'AbortError') return;
        setError(cause.message);
        setResults([]);
        setState('error');
      });
    return () => controller.abort();
  }, [submitted]);

  const shown = results.slice(0, RENDER_LIMIT);

  return (
    <section className="panel">
      <h2>Candidate search</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          setSubmitted(query.trim());
        }}
      >
        <div className="row">
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search name or occupation, e.g. bartender"
            aria-label="Search candidates"
            data-testid="search-input"
          />
          <button type="submit" disabled={state === 'loading'} data-testid="search-button">
            Search
          </button>
        </div>
      </form>

      <Status state={state} error={error} empty={`No candidates match “${submitted}”.`} />

      {state === 'ready' && (
        <>
          <p className="count" data-testid="count">
            {results.length.toLocaleString()} {results.length === 1 ? 'candidate' : 'candidates'}
            {submitted ? ` matching “${submitted}”` : ' (all)'}
            {results.length > RENDER_LIMIT && ` — showing the first ${RENDER_LIMIT}`}
          </p>
          <ul data-testid="results">
            {shown.map((candidate) => (
              <li key={candidate.id} data-testid="result-row">
                <div className="name">{candidate.name}</div>
                <div className="occupation">{candidate.occupation ?? 'Occupation not on record'}</div>
                <ProfileToggle
                  open={profileId === candidate.id}
                  onClick={() => setProfileId(profileId === candidate.id ? null : candidate.id)}
                />
                {profileId === candidate.id && (
                  <CandidateProfile candidateId={candidate.id}>
                    <AddToRequisition
                      openRequisitions={openRequisitions}
                      newTitle={newTitle}
                      onAdd={(chosen) =>
                        onAdd({ candidateId: candidate.id, name: candidate.name }, chosen)
                      }
                    />
                  </CandidateProfile>
                )}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
