{{ config(tags=["ground_truth"]) }}

/*
Tactic-level recall (docs/04): the right kind of activity, wrong specific
technique. One row per order per tactic in the technique catalog.

`actual`: any technique of that tactic was attempted in the run.
`predicted`: the order names the tactic in identified_tactics, or names one of
its techniques. The second route is how the baseline, which names no tactics,
earns tactic credit.

Built on fct_technique_evaluations, so it inherits the eval snapshot and the
headless filter. Tactics named that no catalog technique has are ignored.
*/

with from_techniques as (
    select
        order_id,
        session_id,
        source,
        attack_tactic_id,
        bool_or(predicted) as technique_predicted,
        bool_or(actual) as actual
    from {{ ref('fct_technique_evaluations') }}
    group by order_id, session_id, source, attack_tactic_id
),

named_tactics as (
    select distinct
        order_id,
        unnest(from_json(identified_tactics, '["VARCHAR"]')) as attack_tactic_id
    from {{ ref('fct_intervention_orders') }}
    where not parse_failed
)

select
    t.order_id,
    t.session_id,
    t.source,
    t.attack_tactic_id,
    t.actual,
    (t.technique_predicted or n.order_id is not null) as predicted
from from_techniques as t
left join named_tactics as n
    on t.order_id = n.order_id and t.attack_tactic_id = n.attack_tactic_id
