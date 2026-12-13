/* The evaluation marts score int_eval_snapshot's one row. Whenever there is a
prediction that isn't the console's, there must be exactly one: none would empty
every evaluation table without an error. A warehouse with no such prediction
returns no row, and that passes. */

select count(*) as snapshot_rows
from {{ ref('int_eval_snapshot') }}
having
    count(*) != 1
    and exists (
        select 1
        from {{ ref('fct_intervention_orders') }} as o
        where o.snapshot_id != 'console'
    )
