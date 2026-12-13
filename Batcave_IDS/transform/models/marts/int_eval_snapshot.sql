/*
The one snapshot the evaluation marts score: the `eval_snapshot` var when set,
otherwise the latest triage run. The console finale's snapshot is never the
default, so a warehouse holding only console predictions returns no row.

Untagged: an id and nothing else, from neither side of the leakage boundary.

It reads fct_intervention_orders, not the raw source, which keeps it on the
downstream side of the Python triage step (orchestration/definitions.py).
*/

-- Without this, setting the var would remove the only ref and with it the
-- model's place in the graph.
-- depends_on: {{ ref('fct_intervention_orders') }}

{% set requested = var('eval_snapshot', none) %}

{% if requested %}

    select '{{ requested | string | replace("'", "''") }}' as snapshot_id

{% else %}

    select snapshot_id
    from {{ ref('fct_intervention_orders') }}
    where snapshot_id != 'console'
    group by snapshot_id
    order by max(issued_at) desc, snapshot_id desc
    limit 1

{% endif %}
