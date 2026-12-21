-- Synthetic dbt model: deterministic invoice grain for Northstar.
select
    invoice_id,
    account_id,
    cast(amount as decimal(12, 2)) as amount,
    cast(tax as decimal(12, 2)) as tax,
    currency,
    status,
    cast(posted_date as date) as posted_date,
    cast(due_date as date) as due_date
from {{ ref('raw_invoices') }}
