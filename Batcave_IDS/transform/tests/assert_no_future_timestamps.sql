/* docs/02: no received_at more than 5 minutes ahead of the build.

   received_at, never client_ts. Quarantined request rows are left out: the
   clock-skew pathology stamps about 1% of requests an hour ahead on purpose,
   staging flags those (future_received_at) and they are counted there. This
   catches what that flag does not: a request whose landing time is ahead too,
   and every other event kind, none of which has a quarantine step. */

with received as (
    select
        'request' as event_kind,
        event_id,
        received_at
    from {{ ref('stg_attack_events') }}
    where not is_quarantined
    union all
    select
        'attempt' as event_kind,
        event_id,
        received_at
    from {{ ref('stg_attack_attempts') }}
    union all
    select
        'attack_run' as event_kind,
        event_id,
        received_at
    from {{ ref('stg_attack_runs') }}
    union all
    select
        'chat_turn' as event_kind,
        event_id,
        received_at
    from {{ ref('stg_botchat_turns') }}
    union all
    select
        'counterstrike' as event_kind,
        event_id,
        received_at
    from {{ ref('stg_counterstrike_events') }}
)

select *
from received
where received_at > current_timestamp + interval 5 minute
