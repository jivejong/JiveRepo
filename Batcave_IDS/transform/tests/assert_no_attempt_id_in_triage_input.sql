/*
Belt and braces on the correlation key (docs/02).

assert_no_ground_truth_leakage walks lineage, which is the real protection.
This is the cheap column-level complement: no model the triage LLM may read can
carry `attempt_id`, because grouping requests by it reveals the attempt
boundaries the model is supposed to infer, or `headers`, the raw JSON that
contains X-Attempt-Id along with the rest of the simulator's control channel.

Covers every model tagged triage_input, found by tag. Their columns can only be
checked once they are built, and dbt orders a test by its refs, which it needs
written out here. So a tagged model missing from this list fails the test rather
than being skipped or checked too early:

-- depends_on: {{ ref('stg_attack_events') }}
-- depends_on: {{ ref('stg_botchat_turns') }}
-- depends_on: {{ ref('int_session_events') }}
-- depends_on: {{ ref('int_session_features_observed') }}
-- depends_on: {{ ref('fct_attack_events') }}
-- depends_on: {{ ref('fct_botchat_turns') }}
-- depends_on: {{ ref('mart_threat_scores') }}
*/

{% set tagged = [] %}
{% set unlisted = [] %}
{% if execute %}
    {% for node in graph.nodes.values() %}
        {% if node.resource_type == 'model' and 'triage_input' in node.tags %}
            {% do tagged.append(node.name) %}
            {% if node.unique_id not in model.depends_on.nodes %}
                {% do unlisted.append(node.name) %}
            {% endif %}
        {% endif %}
    {% endfor %}
    {% if not tagged %}
        {{ exceptions.raise_compiler_error("no model is tagged triage_input") }}
    {% endif %}
{% endif %}

select
    table_name,
    column_name as problem
from information_schema.columns
where
    lower(column_name) in ('attempt_id', 'headers')
    and table_name in ('{{ tagged | join("', '") }}')

{% for name in unlisted %}
union all
select
    '{{ name }}' as table_name,
    'tagged triage_input but not in this test''s depends_on list' as problem
{% endfor %}
