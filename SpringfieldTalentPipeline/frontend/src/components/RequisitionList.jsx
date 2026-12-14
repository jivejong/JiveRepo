import { Status } from './Status.jsx';

/**
 * A list of requisitions that can be hidden. `name` is "open" or "closed"; `actions` renders a
 * row's buttons.
 */
export default function RequisitionList({
  name,
  title,
  requisitions,
  state,
  error,
  actions,
  collapsed,
  onToggle,
}) {
  const toggleLabel = collapsed ? 'Show' : 'Hide';

  return (
    <section className="panel">
      <div className="panel-head">
        <h2>{title}</h2>
        <button
          type="button"
          className="link"
          onClick={onToggle}
          aria-expanded={!collapsed}
          aria-label={`${toggleLabel} ${name} requisitions`}
          data-testid={`toggle-${name}-requisitions`}
        >
          {toggleLabel}
        </button>
      </div>
      {!collapsed && (
        <Status
          state={state}
          error={error}
          empty={`No ${name} requisitions.`}
          testId={`${name}-requisitions`}
        />
      )}
      {!collapsed && requisitions.length > 0 && (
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
