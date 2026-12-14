import { useState } from 'react';
import { Status } from './Status.jsx';

const NEW = 'new';

/**
 * Adds a searched candidate to a requisition: an open one, or a new one made from the form above.
 * `onAdd` receives the chosen requisition, or null for a new one.
 */
export default function AddToRequisition({ openRequisitions, newTitle, onAdd }) {
  const [target, setTarget] = useState('');
  const [state, setState] = useState('idle');
  const [error, setError] = useState(null);

  async function submit(event) {
    event.preventDefault();
    setState('loading');
    setError(null);
    try {
      await onAdd(target === NEW ? null : openRequisitions.find((r) => r.id === target));
    } catch (cause) {
      setError(cause.message);
      setState('error');
    }
  }

  return (
    <>
      <form onSubmit={submit}>
        <div className="row">
          <select
            value={target}
            onChange={(event) => setTarget(event.target.value)}
            aria-label="Requisition to add this candidate to"
            data-testid="add-target"
          >
            <option value="">Choose a requisition…</option>
            <option value={NEW}>New requisition from the form: {newTitle}</option>
            {openRequisitions.map((requisition) => (
              <option key={requisition.id} value={requisition.id}>
                {requisition.title} · opened {requisition.openedDate}
              </option>
            ))}
          </select>
          <button type="submit" disabled={!target || state === 'loading'} data-testid="add-submit">
            {state === 'loading' ? 'Adding…' : 'Add to requisition'}
          </button>
        </div>
      </form>
      <Status state={state} error={error} testId="add" />
    </>
  );
}
