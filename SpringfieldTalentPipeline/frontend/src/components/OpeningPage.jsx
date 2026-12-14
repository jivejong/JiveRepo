import { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import RequisitionForm from './RequisitionForm.jsx';
import OpenRequisitions from './OpenRequisitions.jsx';
import CandidateSearch from './CandidateSearch.jsx';

const DEFAULT_DRAFT = {
  title: 'Bartender',
  department: 'Food & Beverage',
  targetKeywords: 'bartender tavern bar drinks',
  hiringManager: 'Marge Simpson',
};

/** The open requisitions, fetched each time the opening page is shown. */
function useOpenRequisitions() {
  const [requisitions, setRequisitions] = useState([]);
  const [state, setState] = useState('loading');
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    api
      .openRequisitions(controller.signal)
      .then((data) => {
        setRequisitions(data);
        setState(data.length === 0 ? 'empty' : 'ready');
      })
      .catch((cause) => {
        if (cause.name === 'AbortError') return;
        setError(cause.message);
        setState('error');
      });
    return () => controller.abort();
  }, []);

  async function cancel(requisition) {
    const question = `Delete “${requisition.title}”? It is cancelled, and its history is kept.`;
    if (!window.confirm(question)) return;
    try {
      await api.cancelRequisition(requisition.id);
      setRequisitions((list) => list.filter((r) => r.id !== requisition.id));
      setState('ready');
    } catch (cause) {
      setError(cause.message);
      setState('error');
    }
  }

  return { requisitions, state, error, cancel };
}

/**
 * The page shown before a requisition is chosen: open a new one, pick up an open one, or search the
 * pool and add someone straight to either.
 */
export default function OpeningPage({ onCreated, onFill, onAdd }) {
  const [draft, setDraft] = useState(DEFAULT_DRAFT);
  const [showSearch, setShowSearch] = useState(false);
  const open = useOpenRequisitions();

  async function add(candidate, chosen) {
    const target = chosen ?? (await api.createRequisition(draft));
    await onAdd(target, candidate);
  }

  return (
    <>
      <RequisitionForm values={draft} onChange={setDraft} onCreated={onCreated} />
      <OpenRequisitions
        requisitions={open.requisitions}
        state={open.state}
        error={open.error}
        onFill={onFill}
        onDelete={open.cancel}
      />
      <section className="panel secondary">
        <button
          type="button"
          onClick={() => setShowSearch((shown) => !shown)}
          data-testid="toggle-search"
        >
          {showSearch ? 'Hide' : 'Show'} candidate search
        </button>
        {showSearch && (
          <CandidateSearch
            openRequisitions={open.requisitions}
            newTitle={draft.title}
            onAdd={add}
          />
        )}
      </section>
    </>
  );
}
