# Data model

The grain of `fact_orders` is one row per product in an order.

```mermaid
erDiagram
    dim_users ||--o{ fact_orders : "placed by"
    dim_products ||--o{ fact_orders : "contains"
    dim_payment_methods ||--o{ fact_orders : "paid with"
    dim_date ||--o{ fact_orders : "placed on"

    fact_orders {
        int order_item_id PK
        text user_sk FK
        text product_sk FK
        int payment_method_id FK
        int date_id FK
        int order_id
        text order_status
        int quantity
        numeric unit_price
        numeric total_line_amount
    }
    dim_users {
        text user_sk PK
        int user_id
        text email
        timestamp valid_from
        timestamp valid_to
        boolean is_current
    }
    dim_products {
        text product_sk PK
        int product_id
        numeric list_price
        text category_name
        int stock
        timestamp valid_from
        timestamp valid_to
        boolean is_current
    }
    dim_payment_methods {
        int payment_method_id PK
        text payment_method_name
    }
    dim_date {
        int date_id PK
        date full_date
        text day_name
        boolean is_weekend
    }
```

## How each attribute changes

| Dimension | Keeps history (Type 2) | Shows the current value (Type 1) |
|---|---|---|
| `dim_products` | price, category | name, description, stock |
| `dim_users` | first name, last name, email | – |
| `dim_payment_methods` | – | name, description |

- Snapshots compare the Type 2 columns and open a new version when one changes.
- Stock is not a Type 2 attribute: it changes with every sale and would open a version each time.
- The first version of each row is valid from 1900. The history before the first snapshot is unknown, so older orders point to that version.

## Why the fact table uses surrogate keys

A product with two versions has two rows in `dim_products` with the same `product_id`. Joining sales by `product_id` would count each sale twice. `fact_orders` stores `product_sk` instead: the version that was valid when the order was placed.
