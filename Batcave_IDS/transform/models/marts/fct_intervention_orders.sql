/*
Neither triage_input nor ground_truth: this is the triage system's OUTPUT
(both LLM and baseline), not something fed to a model or an answer key.
docs/04's field table: `threat_score` comes from the analytics layer, never
the LLM - joined in here from mart_threat_scores, not read from the
predictions table.

One row per (snapshot_id, session_id, source) - both `llm` and `baseline` orders live
here side by side (the `source` column), same shape, so
fct_triage_evaluations and fct_technique_evaluations can score both without
a fork.

The LLM often drops a slug's numeric prefix (`bane` for `60-bane`). A name that
matches exactly one villain that way is resolved here, for the suspect and the
alternates. raw_triage_predictions keeps what the model wrote, and
`villain_slug_malformed` marks the suspects that needed it, so the rate stays
reportable. `hallucinated_villain` is left for names that match no villain.
services/triage/llm.py's resolve_villain_slug applies the same rule to the
console finale, which reads the LLM's answer before this model runs.
*/

with villain_names as (
    select
        villain_slug,
        regexp_replace(villain_slug, '^[0-9]+-', '') as bare_name
    from {{ ref('dim_villains') }}
),

alternates as (
    select
        order_id,
        unnest(from_json(alternate_suspects, '["VARCHAR"]')) as suspect,
        generate_subscripts(from_json(alternate_suspects, '["VARCHAR"]'), 1) as position
    from {{ source('triage', 'raw_triage_predictions') }}
),

resolved_alternates as (
    select
        a.order_id,
        cast(
            to_json(list(coalesce(v.villain_slug, a.suspect) order by a.position)) as varchar
        ) as alternate_suspects
    from alternates as a
    left join villain_names as v on a.suspect = v.bare_name
    group by a.order_id
)

select
    p.order_id,
    p.snapshot_id,
    p.session_id,
    p.run_id,
    p.source,
    p.prompt_version,
    p.model_name,
    p.issued_at,

    t.threat_score,

    p.threat_level,
    p.suspected_villain as suspected_villain_raw,
    p.suspected_archetype,
    p.confidence,
    p.identified_techniques,
    p.identified_tactics,
    p.reconstructed_stage_reached,
    p.reasoning,
    p.in_person_intervention_required,
    p.recommended_countermeasures,
    p.attack_pattern_summary,

    p.parse_failed,
    p.hallucinated_technique_count,
    p.latency_ms,
    p.input_tokens,
    p.output_tokens,
    coalesce(v.villain_slug, p.suspected_villain) as suspected_villain,
    coalesce(ra.alternate_suspects, p.alternate_suspects) as alternate_suspects,
    v.villain_slug is not null as villain_slug_malformed,
    p.hallucinated_villain and v.villain_slug is null as hallucinated_villain
from {{ source('triage', 'raw_triage_predictions') }} as p
left join {{ ref('mart_threat_scores') }} as t on p.session_id = t.session_id
left join villain_names as v on p.suspected_villain = v.bare_name
left join resolved_alternates as ra on p.order_id = ra.order_id
