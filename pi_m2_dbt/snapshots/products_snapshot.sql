{% snapshot products_snapshot %}

{#- Stock is left out on purpose: it changes with every sale and would open a new version each time. #}
{{
    config(
      target_schema='snapshots',
      unique_key='product_id',
      strategy='check',
      check_cols=['current_price', 'category_id'],
    )
}}

select * from {{ ref('stg_products') }}

{% endsnapshot %}
