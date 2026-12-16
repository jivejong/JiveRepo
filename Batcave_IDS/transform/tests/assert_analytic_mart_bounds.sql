/* R-044: composite key uniqueness and rate bounds across the analytic marts.
   Returns rows only if any invariant fails. */

select
    'mart_killchain_funnel_duplicate' as violation,
    cast(stage as varchar) || ':' || villain_slug as detail
from {{ ref('mart_killchain_funnel') }}
group by stage, villain_slug
having count(*) > 1

union all

select
    'mart_killchain_funnel_bounds' as violation,
    cast(stage as varchar) || ':' || villain_slug as detail
from {{ ref('mart_killchain_funnel') }}
where
    clear_rate < 0
    or clear_rate > 1
    or sessions_cleared < 0
    or sessions_cleared > sessions_entered

union all

select
    'mart_technique_efficacy_duplicate' as violation,
    technique_id || ':' || villain_slug as detail
from {{ ref('mart_technique_efficacy') }}
group by technique_id, villain_slug
having count(*) > 1

union all

select
    'mart_technique_efficacy_bounds' as violation,
    technique_id || ':' || villain_slug as detail
from {{ ref('mart_technique_efficacy') }}
where
    observed_success_rate < 0
    or observed_success_rate > 1
    or (
        scoreable_success_rate is not null
        and (scoreable_success_rate < 0 or scoreable_success_rate > 1)
    )
    -- avg(0.95) in DuckDB double arithmetic yields 0.9500000000000001.
    or (
        mean_computed_probability is not null
        and (
            mean_computed_probability < 0.02 - 1e-9
            or mean_computed_probability > 0.95 + 1e-9
        )
    )

union all

select
    'mart_remediation_duplicate' as violation,
    source || ':' || technique_id as detail
from {{ ref('mart_remediation') }}
group by source, technique_id
having count(*) > 1
