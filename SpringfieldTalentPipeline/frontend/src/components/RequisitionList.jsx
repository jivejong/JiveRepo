import { Status } from './Status.jsx';

/** A list of requisitions. `name` is "open" or "closed"; `actions` renders a row's buttons. */
export default function RequisitionList({ name, title, requisitions, state, error, actions }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      <Status
        state={state}
        error={error}
        empty={`No ${name} requisitions.`}
        testId={`${name}-requisitions`}
      />
      {requisitions.length > 0 && (
        <ul className="requisitions" data-testid={`${name}-requisitions`}>
          {requisitions.map((requisition) => (
            <li key={requisition.id} data-testid={`${name}-requisition-row`}>
              <div className="match-main">
                <span className="name">{requisition.title}</span>
                <span className="occupation">
                  {[requisition.department, requisition.hiringManager].filter(Boolean).join(' · ')}
                  {` · opened ${requisition.openedDate}`}
                </span>
                {requisition.hiredCandidates.length > 0 && (
                  <span className="occupation" data-testid="hired-candidates">
                    Hired: {requisition.hiredCandidates.join(', ')}
                  </span>
                )}
              </div>
              {actions?.(requisition)}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
