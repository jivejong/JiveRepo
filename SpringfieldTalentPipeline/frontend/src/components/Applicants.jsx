import { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import { Status } from './Status.jsx';

const NONE = [];

/**
 * The applications made to a requisition. Fetched again whenever `active` turns true or
 * `applicationId` changes, because a stage can move on the other pages.
 */
export function useApplicants(requisitionId, active, applicationId) {
  const [fetched, setFetched] = useState({ requisitionId: null, list: NONE, error: null });

  useEffect(() => {
    if (!requisitionId || !active) return undefined;
    const controller = new AbortController();
    api
      .applicants(requisitionId, controller.signal)
      .then((list) => setFetched({ requisitionId, list, error: null }))
      .catch((cause) => {
        if (cause.name === 'AbortError') return;
        setFetched({ requisitionId, list: NONE, error: cause.message });
      });
    return () => controller.abort();
  }, [requisitionId, active, applicationId]);

  // What was fetched for another requisition is never shown against this one.
  return fetched.requisitionId === requisitionId ? fetched : { list: NONE, error: null };
}

/** Who has applied, with a way back into any application that is still going. */
export default function Applicants({ applicants, error, onContinue, isDisabled }) {
  if (!error && applicants.length === 0) return null;

  return (
    <section className="panel" data-testid="applicants">
      <h2>Applicants</h2>
      {error && <Status state="error" error={error} testId="applicants" />}
      <ul className="requisitions">
        {applicants.map((applicant) => (
          <li key={applicant.id} data-testid="applicant-row">
            <div className="match-main">
              <span className="name">{applicant.candidateName ?? 'Unknown candidate'}</span>
              <span className="occupation" data-testid="applicant-stage">
                {applicant.currentStage}
              </span>
            </div>
            {applicant.allowedNextStages.length > 0 && (
              <button
                type="button"
                onClick={() => onContinue(applicant)}
                disabled={isDisabled(applicant)}
                data-testid="continue-application"
              >
                Continue
              </button>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
