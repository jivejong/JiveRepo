-- Full-text search index backing GET /api/requisitions/{id}/matches.
--
-- This lives here rather than in a JPA annotation because @Table(indexes=...) cannot express a
-- functional index, and there are no Flyway migrations yet (docs/IMPLEMENTATION_PLAN.md leaves
-- schema versioning optional for v1). Runs after Hibernate creates the tables, thanks to
-- spring.jpa.defer-datasource-initialization, and IF NOT EXISTS makes it safe on every startup.
--
-- The to_tsvector expression must stay character-for-character identical to the one in
-- CandidateMatchRepository, or Postgres will not use this index and will scan sequentially.
CREATE INDEX IF NOT EXISTS idx_candidate_occupation_fts
    ON candidate
    USING GIN (to_tsvector('english', coalesce(occupation, '')));

-- Full-text index backing occupation matching for offers, mirroring the candidate index above.
-- The expression must stay identical to the one in OccupationWageRepository or Postgres will not
-- use it.
CREATE INDEX IF NOT EXISTS idx_occupation_wage_title_fts
    ON occupation_wage
    USING GIN (to_tsvector('english', occ_title));

-- A requisition somebody has been hired into is closed. PipelineService marks it FILLED as the
-- hire happens; this brings rows written before that rule into line, and is a no-op after.
UPDATE requisition
SET status = 'FILLED'
WHERE status = 'OPEN'
  AND EXISTS (SELECT 1
              FROM job_application
              WHERE job_application.requisition_id = requisition.id
                AND job_application.current_stage = 'HIRED');

-- Applications saved before the version column existed have no version, and Hibernate's optimistic
-- lock cannot increment a missing one, so every move on them failed. A no-op once they have one.
UPDATE job_application
SET version = 0
WHERE version IS NULL;
