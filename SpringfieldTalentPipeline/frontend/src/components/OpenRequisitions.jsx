import { Status } from './Status.jsx';

/** The requisitions still being worked on. Fill opens its matches; Delete cancels it. */
export default function OpenRequisitions({ requisitions, state, error, onFill, onDelete }) {
  return (
    <section className="panel">
      <h2>Open requisitions</h2>
      <Status
        state={state}
        error={error}
        empty="No open requisitions."
        testId="open-requisitions"
      />
      {requisitions.length > 0 && (
        <ul className="requisitions" data-testid="open-requisitions">
          {requisitions.map((requisition) => (
            <li key={requisition.id} data-testid="open-requisition-row">
              <div className="match-main">
                <span className="name">{requisition.title}</span>
                <span className="occupation">
                  {[requisition.department, requisition.hiringManager].filter(Boolean).join(' · ')}
                  {` · opened ${requisition.openedDate}`}
                </span>
              </div>
              <button type="button" onClick={() => onFill(requisition)} data-testid="fill-requisition">
                Fill
              </button>
              <button
                type="button"
                onClick={() => onDelete(requisition)}
                data-testid="delete-requisition"
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
