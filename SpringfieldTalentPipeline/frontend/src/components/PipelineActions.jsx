import { useEffect, useState } from 'react';
import { api, STAGE } from '../lib/api.js';
import { Status } from './Status.jsx';
import OfferForm, { OfferOutcome } from './OfferForm.jsx';

/**
 * Step 5. Extend an offer (walking the application to OFFER first) or reject.
 */
export default function PipelineActions({ application, candidate, onClosed }) {
  const [stage, setStage] = useState(application.currentStage);
  const [allowed, setAllowed] = useState(application.allowedNextStages);
  const [state, setState] = useState('idle');
  const [error, setError] = useState(null);

  const [walked, setWalked] = useState([]);
  const [offer, setOffer] = useState(null);
  const terminal = stage === STAGE.HIRED || stage === STAGE.REJECTED || stage === STAGE.WITHDRAWN;

  // Tells App the application is over, so the other pages stop offering to reject it.
  useEffect(() => {
    if (terminal) onClosed(stage);
  }, [terminal]);

  /**
   * The walk to OFFER, in order. HIRED is reachable only from OFFER, and sending it from SOURCED is
   * correctly refused with a 409, so Extend offer advances one legal transition at a time. The walk
   * stops at OFFER because the last hop needs a salary from a person, through the offer form.
   */
  const ADVANCE_PATH = [STAGE.SOURCED, STAGE.SCREENING, STAGE.INTERVIEWING, STAGE.OFFER];

  async function move(toStage) {
    setState('loading');
    setError(null);
    try {
      const updated = await api.transition(application.id, toStage, `Set to ${toStage} from the demo UI`);
      setStage(updated.currentStage);
      setAllowed(updated.allowedNextStages);
      setState('idle');
      return updated;
    } catch (cause) {
      setError(cause.message);
      setState('error');
      throw cause;
    }
  }

  /**
   * Advances through every remaining stage up to OFFER, one legal transition at a time. Resolves
   * true once the application is at OFFER (immediately, if it already is) and false if a hop failed
   * - the failure has already been put on screen by move().
   */
  async function advanceToOffer() {
    const remaining = ADVANCE_PATH.slice(ADVANCE_PATH.indexOf(stage) + 1);
    setWalked([]);
    for (const next of remaining) {
      try {
        // Sequential on purpose: each transition's legality depends on the one before it landing.
        await move(next);
        setWalked((done) => [...done, next]);
      } catch {
        return false;
      }
    }
    return true;
  }

  return (
    <section className="panel">
      <h2>5 · Decision</h2>
      <p className="hint">
        Current stage: <strong data-testid="current-stage">{stage}</strong>
        {allowed.length > 0 && ` · reachable: ${allowed.join(', ')}`}
        {allowed.length === 0 && ' · terminal, nothing reachable'}
      </p>

      {!terminal && !offer && (
        <OfferForm
          application={application}
          candidate={candidate}
          onBeforeSubmit={advanceToOffer}
          disabled={state === 'loading'}
          onDecided={(result) => {
            setOffer(result);
            setStage(result.currentStage);
            setAllowed(result.allowedNextStages);
          }}
        />
      )}

      {!terminal && !offer && (
        <div className="actions">
          <button
            type="button"
            onClick={() => move(STAGE.REJECTED).catch(() => {})}
            disabled={state === 'loading'}
            data-testid="reject"
          >
            Reject
          </button>
        </div>
      )}

      <Status state={state} error={error} testId="transition" />

      {walked.length > 0 && (
        <p className="hint" data-testid="walked-path">
          Walked: {[application.currentStage, ...walked].join(' → ')}
          {' · '}each hop is a separate legal transition; the walk stops at OFFER, where the offer
          itself is submitted.
        </p>
      )}

      {offer && <OfferOutcome offer={offer} />}
    </section>
  );
}
