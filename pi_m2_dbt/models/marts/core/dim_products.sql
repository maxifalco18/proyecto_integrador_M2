-- One row per version of a product (SCD Type 2 on price and category).
-- Name, description and stock always show the current value (Type 1).
with versions as (
    select
        *,
        row_number() over (partition by product_id order by dbt_valid_from) as version_number
    from {{ ref('products_snapshot') }}
),

current_products as (
    select * from {{ ref('stg_products') }}
),

categories as (
    select * from {{ ref('stg_categories') }}
)

select
    versions.dbt_scd_id as product_sk,
    versions.product_id,
    coalesce(current_products.product_name, versions.product_name) as product_name,
    coalesce(current_products.product_description, versions.product_description) as product_description,
    current_products.stock,
    versions.current_price as list_price,
    categories.category_name,
    categories.category_description,
    {{ scd2_validity('versions') }}
from versions
left join current_products on versions.product_id = current_products.product_id
left join categories on versions.category_id = categories.category_id
