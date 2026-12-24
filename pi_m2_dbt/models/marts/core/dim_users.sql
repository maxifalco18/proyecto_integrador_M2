-- One row per version of a user (SCD Type 2 on name and email).
with versions as (
    select
        *,
        row_number() over (partition by user_id order by dbt_valid_from) as version_number
    from {{ ref('users_snapshot') }}
)

select
    versions.dbt_scd_id as user_sk,
    versions.user_id,
    versions.first_name,
    versions.last_name,
    versions.email,
    versions.created_at,
    {{ scd2_validity('versions') }}
from versions
