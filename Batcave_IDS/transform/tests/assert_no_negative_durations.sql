/* Negative durations are nonsense in a mart even though they are expected in
   raw data: the clock-skew pathology emits ~1% negative response_time_ms
   (docs/03 row 9), which staging clamps to null, flags and counts rather than
   quarantining. The first check below is that clamp.

   What must never be negative is a DERIVED duration, because that would mean
   an event ordered before the thing it follows. */

select
    'stg_attack_events.response_time_ms' as source,
    event_id as offending_key,
    response_time_ms as value
from {{ ref('stg_attack_events') }}
where response_time_ms < 0

union all

select
    'int_session_features_observed.duration_s',
    session_id,
    duration_s
from {{ ref('int_session_features_observed') }}
where duration_s < 0

union all

select
    'int_session_features_observed.time_to_tier3_s',
    session_id,
    time_to_tier3_s
from {{ ref('int_session_features_observed') }}
where time_to_tier3_s < 0

union all

select
    'int_stage_progression.dwell_time_s',
    session_id,
    dwell_time_s
from {{ ref('int_stage_progression') }}
where dwell_time_s < 0
