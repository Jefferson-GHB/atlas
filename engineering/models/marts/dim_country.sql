select distinct country_code from {{ ref('stg_internet') }}
