import { useEffect, useState } from 'react';
import { api } from '../lib/api.js';
import RequisitionForm from './RequisitionForm.jsx';
import RequisitionList from './RequisitionList.jsx';
import CandidateSearch from './CandidateSearch.jsx';

const DEFAULT_DRAFT = {
  title: 'Bartender',
  department: 'Food & Beverage',
  targetKeywords: 'bartender tavern bar drinks',
  hiringManager: 'Marge Simpson',
};

/** The requisitions in one status, fetched each time the opening page is shown. */
function useRequisitions(status) {
  const [requisitions, setRequisitions] = useState([]);
  const [state, setState] = useState('loading');
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    api
      .requisitions(status, controller.signal)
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
  }, [status]);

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
 * The page shown before a requisition is chosen: open a new one, pick up an open one, look back at
 * closed ones, or search the pool and add someone straight to an open or new one.
 */
export default function OpeningPage({ onCreated, onFill, onAdd, collapsed, onToggleList }) {
  const [draft, setDraft] = useState(DEFAULT_DRAFT);
  const [showSearch, setShowSearch] = useState(false);
  const open = useRequisitions('OPEN');
  const closed = useRequisitions('FILLED');

  async function add(candidate, chosen) {
    const target = chosen ?? (await api.createRequisition(draft));
    await onAdd(target, candidate);
  }

  return (
    <>
      <RequisitionForm values={draft} onChange={setDraft} onCreated={onCreated} />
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
      <RequisitionList
        name="open"
        title="Open requisitions"
        collapsed={collapsed.open}
        onToggle={() => onToggleList('open')}
        requisitions={open.requisitions}
        state={open.state}
        error={open.error}
        actions={(requisition) => (
          <>
            <button type="button" onClick={() => onFill(requisition)} data-testid="fill-requisition">
              Fill
            </button>
            <button
              type="button"
              onClick={() => open.cancel(requisition)}
              data-testid="delete-requisition"
            >
              Delete
            </button>
          </>
        )}
      />
      <RequisitionList
        name="closed"
        title="Closed requisitions"
        requisitions={closed.requisitions}
        state={closed.state}
        error={closed.error}
        collapsed={collapsed.closed}
        onToggle={() => onToggleList('closed')}
      />
    </>
  );
}
