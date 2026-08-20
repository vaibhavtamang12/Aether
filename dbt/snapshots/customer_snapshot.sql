{% snapshot customer_snapshot %}
{{ config(target_schema='snapshots', unique_key='customer_id', strategy='timestamp', updated_at='updated_at') }}
select * from {{ source('silver', 'customers') }}
{% endsnapshot %}