select country as country_code, cast(year as integer) as observation_year,
       cast(value as double) as internet_pct
from {{ ref('observations') }}
