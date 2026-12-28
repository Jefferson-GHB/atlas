select observation_year, count(*) as expected_countries,
       count(internet_pct) as observed_countries,
       count(*) - count(internet_pct) as missing_countries,
       avg(internet_pct) as unweighted_mean_pct
from {{ ref('fct_internet') }}
group by observation_year
