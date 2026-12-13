/*
The three chat features are structurally zero in Track A (nothing produces
chat_turn events until Track B). They are carried anyway so the triage model's
input contract does not change shape across the Track boundary.

That only stays safe if they are NOT threat-score components. If they were,
Track B landing real values would silently shift every historical score and
make Track A's recorded numbers non-comparable — with nothing flagging it.

It reads information_schema, so it names mart_threat_scores as a dependency for
dbt to build the table first, and fails if the table is not there at all.
*/

-- depends_on: {{ ref('mart_threat_scores') }}

with threat_score_columns as (
    select column_name
    from information_schema.columns
    where lower(table_name) = 'mart_threat_scores'
)

select column_name
from threat_score_columns
where
    lower(column_name) in (
        'chat_turns_completed',
        'probe_engagement_ratio',
        'intent_flags_triggered'
    )

union all

select 'mart_threat_scores is missing' as column_name
where not exists (select 1 from threat_score_columns)
