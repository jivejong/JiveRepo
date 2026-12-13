/* fct_intervention_orders resolves a slug that lost its numeric prefix by the
   name alone. Two villains sharing a name would make that a guess, and would
   duplicate the order. */
select regexp_replace(villain_slug, '^[0-9]+-', '') as bare_name
from {{ ref('dim_villains') }}
group by 1
having count(*) > 1
