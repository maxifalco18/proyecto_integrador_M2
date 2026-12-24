-- Answers to the business questions of the project.
-- Run "dbt compile" and execute target/compiled/pi_m2_dbt/analyses/business_questions.sql.
--
-- Dimensions keep one row per version, so sales are joined by surrogate key (product_sk,
-- user_sk) and questions about today use only the current version (is_current).

-- 1. SALES

-- Best-selling products (top 10)
select p.product_name, sum(f.quantity) as units_sold
from {{ ref('fact_orders') }} f
join {{ ref('dim_products') }} p on f.product_sk = p.product_sk
group by p.product_id, p.product_name
order by units_sold desc
limit 10;

-- Average order value
select round(avg(order_amount), 2) as average_order_value
from (
    select order_id, sum(total_line_amount) as order_amount
    from {{ ref('fact_orders') }}
    group by order_id
) orders;

-- Units and revenue by category
select p.category_name, sum(f.quantity) as units_sold, sum(f.total_line_amount) as revenue
from {{ ref('fact_orders') }} f
join {{ ref('dim_products') }} p on f.product_sk = p.product_sk
group by p.category_name
order by revenue desc;

-- Orders by day of the week
select d.day_name, count(distinct f.order_id) as orders
from {{ ref('fact_orders') }} f
join {{ ref('dim_date') }} d on f.date_id = d.date_id
group by d.day_of_week, d.day_name
order by orders desc;

-- Orders and revenue by month, with the change from the previous month
select
    d.year,
    d.month,
    count(distinct f.order_id) as orders,
    sum(f.total_line_amount) as revenue,
    count(distinct f.order_id) - lag(count(distinct f.order_id)) over (order by d.year, d.month) as orders_change
from {{ ref('fact_orders') }} f
join {{ ref('dim_date') }} d on f.date_id = d.date_id
group by d.year, d.month
order by d.year, d.month;

-- 2. PAYMENTS

-- Most used payment methods
select m.payment_method_name, count(distinct f.order_id) as orders
from {{ ref('fact_orders') }} f
join {{ ref('dim_payment_methods') }} m on f.payment_method_id = m.payment_method_id
group by m.payment_method_name
order by orders desc;

-- 3. USERS

-- New users by month
select date_trunc('month', created_at)::date as month, count(*) as new_users
from {{ ref('dim_users') }}
where is_current
group by 1
order by 1;

-- Users who spent the most (top 10), with their current name
select c.first_name, c.last_name, sum(f.total_line_amount) as total_spent
from {{ ref('fact_orders') }} f
join {{ ref('dim_users') }} u on f.user_sk = u.user_sk
join {{ ref('dim_users') }} c on u.user_id = c.user_id and c.is_current
group by c.user_id, c.first_name, c.last_name
order by total_spent desc
limit 10;

-- 4. PRODUCTS AND STOCK

-- Products with high stock (more than 50) and low sales (fewer than 5 units)
with units as (
    select p.product_id, sum(f.quantity) as units_sold
    from {{ ref('fact_orders') }} f
    join {{ ref('dim_products') }} p on f.product_sk = p.product_sk
    group by p.product_id
)
select p.product_name, p.stock, coalesce(units.units_sold, 0) as units_sold
from {{ ref('dim_products') }} p
left join units on p.product_id = units.product_id
where p.is_current and p.stock > 50 and coalesce(units.units_sold, 0) < 5
order by p.stock desc;
