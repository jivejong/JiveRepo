import { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import { Status } from './Status.jsx';

/** The link that opens and closes a profile under a candidate's row. */
export function ProfileToggle({ open, onClick }) {
  return (
    <button type="button" className="link" onClick={onClick} data-testid="view-profile">
      {open ? 'Hide profile' : 'View profile'}
    </button>
  );
}

/** A candidate's pool record, shown under the row that opened it. Actions go in `children`. */
export default function CandidateProfile({ candidateId, children }) {
  const [profile, setProfile] = useState(null);
  const [state, setState] = useState('loading');
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    api
      .candidate(candidateId, controller.signal)
      .then((data) => {
        setProfile(data);
        setState('ready');
      })
      .catch((cause) => {
        if (cause.name === 'AbortError') return;
        setError(cause.message);
        setState('error');
      });
    return () => controller.abort();
  }, [candidateId]);

  return (
    <div className="profile" data-testid="candidate-profile">
      <Status state={state} error={error} testId="profile" />
      {profile && (
        <>
          <ProfileDetails {...profile} />
          {children}
        </>
      )}
    </div>
  );
}

function ProfileDetails({ candidate, catchphrases }) {
  return (
    <div data-testid="profile-details">
      {candidate.portraitUrl && (
        <img src={candidate.portraitUrl} alt={`Portrait of ${candidate.name}`} />
      )}
      <dl>
        <dt>Occupation</dt>
        <dd>{candidate.occupation ?? 'Not on record'}</dd>
        <dt>Age</dt>
        <dd>{candidate.age ?? 'Not on record'}</dd>
        <dt>Gender</dt>
        <dd>{candidate.gender ?? 'Not on record'}</dd>
        <dt>Status</dt>
        <dd>{candidate.characterStatus ?? 'Not on record'}</dd>
      </dl>
      {catchphrases.length > 0 && (
        <ul className="catchphrases">
          {catchphrases.slice(0, 3).map((phrase) => (
            <li key={phrase}>“{phrase}”</li>
          ))}
        </ul>
      )}
    </div>
  );
}
