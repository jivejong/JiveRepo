import { useRef, useState } from 'react';
import { api, STAGE } from './lib/api.js';
import titleImage from '../images/Springfield.png';
import OpeningPage from './components/OpeningPage.jsx';
import MatchList from './components/MatchList.jsx';
import Applicants, { useApplicants } from './components/Applicants.jsx';
import FitScore from './components/FitScore.jsx';
import Interview from './components/Interview.jsx';
import PipelineActions from './components/PipelineActions.jsx';
import PageNav from './components/PageNav.jsx';
import { Status } from './components/Status.jsx';

/** A 409 is a legitimate answer rather than a fault, so say so plainly. */
function applicationError(cause, name) {
  return cause.status === 409
    ? `${name} already has an active application for this requisition.`
    : cause.message;
}

/**
 * The five-step flow across four pages: requisition + applications (steps 1-2), fit score (3),
 * mock interview (4) and decision (5). Nothing is routed - `page` is plain state.
 *
 * Every page that has data stays mounted and the inactive ones are only hidden, never unmounted.
 * Unmounting would throw away the fit score, the interview transcript and the stage the decision
 * page has walked to whenever someone pressed Back, and remounting FitScore would fire a second
 * POST /ai-profile for an application that already has its one row.
 */
export default function App() {
  const [page, setPage] = useState('applications');
  const [requisition, setRequisition] = useState(null);
  const [candidate, setCandidate] = useState(null);
  const [application, setApplication] = useState(null);
  const [applyState, setApplyState] = useState('idle');
  const [applyError, setApplyError] = useState(null);
  // True once the application reaches a terminal stage, when there is nothing left to reject.
  const [closed, setClosed] = useState(false);
  const [rejecting, setRejecting] = useState(false);
  const [rejectError, setRejectError] = useState(null);
  // Which opening page lists are hidden. Kept here so the choice survives leaving that page.
  const [collapsed, setCollapsed] = useState({});

  // The interview lives here rather than in <Interview> because the fit score page's "Generate
  // interview" button starts it before the interview page is shown.
  const [interview, setInterview] = useState(null);
  const [interviewState, setInterviewState] = useState('idle');
  const [interviewError, setInterviewError] = useState(null);
  // Bumped on restart so a generation still in flight for the old application can't land on the
  // next one.
  const restartCount = useRef(0);

  const applicants = useApplicants(requisition?.id, page === 'applications', application?.id);
  const appliedIds = new Set(
    applicants.list
      .filter((a) => a.currentStage !== STAGE.REJECTED && a.currentStage !== STAGE.WITHDRAWN)
      .map((a) => a.candidateId),
  );

  function showPage(next) {
    setPage(next);
    window.scrollTo(0, 0);
  }

  async function startApplication(target, chosen) {
    const created = await api.createApplication(chosen.candidateId, target.id);
    setRequisition(target);
    setCandidate(chosen);
    setApplication({ ...created, requisitionTitle: target.title });
    showPage('fit');
  }

  async function apply(match) {
    setApplyState('loading');
    setApplyError(null);
    setCandidate(match);
    try {
      await startApplication(requisition, match);
      setApplyState('idle');
    } catch (cause) {
      setApplyError(applicationError(cause, match.name));
      setApplyState('error');
      setCandidate(null);
    }
  }

  /** From candidate search. The error is rethrown for the search panel to show. */
  async function addFromSearch(target, chosen) {
    try {
      await startApplication(target, chosen);
    } catch (cause) {
      throw new Error(applicationError(cause, chosen.name));
    }
  }

  /** Picks up an application made earlier, with its stored interview if it has one. */
  async function resume(applicant) {
    if (applicant.id === application?.id) {
      showPage('fit');
      return;
    }
    clearApplication();
    const restartCountAtStart = restartCount.current;
    setApplyState('loading');
    try {
      const sessions = await api.mockInterviews(applicant.id);
      const latest = sessions.find((session) => session.status === 'GENERATED');
      const stored = latest && (await api.interviewSession(latest.sessionId));
      if (restartCountAtStart !== restartCount.current) return;
      if (stored) {
        setInterview(stored);
        setInterviewState('ready');
      }
      setCandidate({ candidateId: applicant.candidateId, name: applicant.candidateName });
      setApplication({ ...applicant, requisitionTitle: requisition.title });
      setApplyState('idle');
      showPage('fit');
    } catch (cause) {
      if (restartCountAtStart !== restartCount.current) return;
      setApplyError(cause.message);
      setApplyState('error');
    }
  }

  async function generateInterview() {
    const restartCountAtStart = restartCount.current;
    setInterviewState('loading');
    setInterviewError(null);
    try {
      const result = await api.mockInterview(application.id);
      if (restartCountAtStart !== restartCount.current) return;
      setInterview(result);
      setInterviewState('ready');
    } catch (cause) {
      if (restartCountAtStart !== restartCount.current) return;
      setInterviewError(cause.message);
      setInterviewState('error');
    }
  }

  /** Step 3's button. An existing transcript is shown as-is rather than paying for another. */
  function openInterview() {
    if (!interview && interviewState !== 'loading') generateInterview();
    showPage('interview');
  }

  function clearApplication() {
    restartCount.current += 1;
    setCandidate(null);
    setApplication(null);
    setApplyState('idle');
    setApplyError(null);
    setInterview(null);
    setInterviewState('idle');
    setInterviewError(null);
    setClosed(false);
    setRejectError(null);
  }

  function restart() {
    clearApplication();
    setRequisition(null);
    showPage('applications');
  }

  async function rejectAndReturn() {
    setRejecting(true);
    setRejectError(null);
    try {
      await api.transition(application.id, STAGE.REJECTED, 'Rejected from the demo UI');
      clearApplication();
      showPage('applications');
    } catch (cause) {
      setRejectError(cause.message);
    }
    setRejecting(false);
  }

  function onClosed(stage) {
    setClosed(true);
    if (stage === STAGE.HIRED) setRequisition((current) => ({ ...current, status: 'FILLED' }));
  }

  const nav = {
    applications: {
      forward: application && { label: 'Continue to fit score →', onClick: () => showPage('fit') },
    },
    fit: {
      back: { label: '← Back to applications', onClick: () => showPage('applications') },
      forward: { label: 'Generate interview', onClick: openInterview },
    },
    interview: {
      back: { label: '← Back to fit score', onClick: () => showPage('fit') },
      forward: { label: 'Go to decision →', onClick: () => showPage('decision') },
    },
    decision: {
      back: { label: '← Back to interview', onClick: () => showPage('interview') },
    },
  }[page];
  const canReject = (page === 'fit' || page === 'interview') && !closed;

  return (
    <div className="app">
      <header>
        <h1 className="title">
          <img src={titleImage} alt="Springfield Talent Pipeline" />
        </h1>
        <p className="subtitle">
          Open a requisition, rank the pool against it, apply a candidate, score them, interview
          them, decide.
        </p>
      </header>

      <div hidden={page !== 'applications'} data-testid="page-applications">
        {!requisition && (
          <OpeningPage
            onCreated={setRequisition}
            onFill={setRequisition}
            onAdd={addFromSearch}
            collapsed={collapsed}
            onToggleList={(name) => setCollapsed((now) => ({ ...now, [name]: !now[name] }))}
          />
        )}

        {requisition && (
          <section className="panel requisition-summary" data-testid="requisition-summary">
            <h2>1 · Requisition</h2>
            <p>
              <strong data-testid="requisition-title">{requisition.title}</strong>
              {requisition.department ? ` · ${requisition.department}` : ''}
              {requisition.hiringManager ? ` · ${requisition.hiringManager}` : ''}
            </p>
            <p className="hint">
              Target keywords: <code>{requisition.targetKeywords}</code> · status {requisition.status}
            </p>
          </section>
        )}

        {requisition && (
          <Applicants
            applicants={applicants.list}
            error={applicants.error}
            onContinue={resume}
            isDisabled={(applicant) =>
              applyState === 'loading' || Boolean(application && application.id !== applicant.id)
            }
          />
        )}

        {requisition && (
          <MatchList
            requisition={requisition}
            onSelect={apply}
            appliedIds={appliedIds}
            selectedCandidateId={candidate?.candidateId}
            disabled={applyState === 'loading' || Boolean(application)}
          />
        )}

        {applyState === 'loading' && (
          <section className="panel">
            <Status state="loading" testId="apply" />
          </section>
        )}
        {applyState === 'error' && (
          <section className="panel">
            <Status state="error" error={applyError} testId="apply" />
          </section>
        )}
      </div>

      {application && candidate && (
        <>
          <div hidden={page !== 'fit'} data-testid="page-fit">
            <FitScore application={application} candidate={candidate} />
          </div>
          <div hidden={page !== 'interview'} data-testid="page-interview">
            <Interview
              candidate={candidate}
              interview={interview}
              state={interviewState}
              error={interviewError}
              onGenerate={generateInterview}
            />
          </div>
          <div hidden={page !== 'decision'} data-testid="page-decision">
            <PipelineActions
              application={application}
              candidate={candidate}
              onClosed={onClosed}
            />
          </div>
        </>
      )}

      {(page !== 'applications' || requisition) && (
        <PageNav
          back={nav.back}
          forward={nav.forward}
          reject={canReject ? { onClick: rejectAndReturn, disabled: rejecting } : null}
          onRestart={restart}
        />
      )}
      {canReject && rejectError && <Status state="error" error={rejectError} testId="nav-reject" />}
    </div>
  );
}
