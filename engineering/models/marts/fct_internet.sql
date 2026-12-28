select country_code || '-' || cast(observation_year as varchar) as observation_id,
       country_code, observation_year, internet_pct,
       internet_pct is not null as is_observed
from {{ ref('stg_internet') }}
