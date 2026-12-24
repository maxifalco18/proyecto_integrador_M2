-- One row per product in an order. Each row points to the version of the product and of
-- the user that was valid when the order was placed, so joining by key never repeats rows.
with order_items as (
    select * from {{ ref('int_order_items_enriched') }}
),

orders as (
    select * from {{ ref('int_orders_enriched') }}
),

products as (
    select * from {{ ref('dim_products') }}
),

users as (
    select * from {{ ref('dim_users') }}
)

select
    order_items.order_item_id,

    -- Foreign keys
    users.user_sk,
    products.product_sk,
    orders.payment_method_id,
    to_char(orders.order_date::date, 'YYYYMMDD')::int as date_id,

    -- Degenerate dimensions
    orders.order_id,
    orders.order_status,

    -- Metrics
    order_items.quantity,
    order_items.unit_price,
    order_items.total_line_amount,

    orders.order_date as created_at

from order_items
join orders on order_items.order_id = orders.order_id
left join products
    on order_items.product_id = products.product_id
    and orders.order_date >= products.valid_from
    and orders.order_date < products.valid_to
left join users
    on orders.user_id = users.user_id
    and orders.order_date >= users.valid_from
    and orders.order_date < users.valid_to
