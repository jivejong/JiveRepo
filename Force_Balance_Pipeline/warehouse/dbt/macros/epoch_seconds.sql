{# Epoch-seconds conversion for Databricks targets (silver ingest_lag_seconds). #}
{% macro epoch_seconds(timestamp_expr) %}
  unix_timestamp({{ timestamp_expr }})
{% endmacro %}
