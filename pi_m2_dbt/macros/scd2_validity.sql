{#- Validity range of a snapshot row, without gaps or nulls.
    The first version starts in 1900: orders older than the first snapshot belong to it. -#}
{% macro scd2_validity(relation) -%}
    case
        when {{ relation }}.version_number = 1 then timestamp '1900-01-01'
        else {{ relation }}.dbt_valid_from
    end as valid_from,
    coalesce({{ relation }}.dbt_valid_to, timestamp '9999-12-31') as valid_to,
    {{ relation }}.dbt_valid_to is null as is_current
{%- endmacro %}
