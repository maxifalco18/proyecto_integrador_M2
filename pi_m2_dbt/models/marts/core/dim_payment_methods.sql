select
    payment_method_id,
    payment_method_name,
    payment_method_description
from {{ ref('stg_payment_methods') }}

union all

-- Orders without a recorded payment point here instead of to a real method
select -1, 'Sin pago registrado', 'La orden no tiene un pago asociado'
