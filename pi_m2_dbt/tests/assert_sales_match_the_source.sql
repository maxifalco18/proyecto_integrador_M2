-- Joining the fact table with its dimensions must not lose or repeat sales.
-- Returns a row, and fails, if the totals differ from the source.
with report as (
    select count(*) as lines, sum(f.total_line_amount) as amount
    from {{ ref('fact_orders') }} f
    join {{ ref('dim_products') }} p on f.product_sk = p.product_sk
    join {{ ref('dim_users') }} u on f.user_sk = u.user_sk
    join {{ ref('dim_payment_methods') }} m on f.payment_method_id = m.payment_method_id
    join {{ ref('dim_date') }} d on f.date_id = d.date_id
),

source as (
    select count(*) as lines, sum(cantidad * preciounitario) as amount
    from {{ source('raw', 'detalleordenes') }}
)

select *
from report, source
where (report.lines, report.amount) is distinct from (source.lines, source.amount)
