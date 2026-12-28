with history as (
    select *, lag(internet_pct) over(partition by country_code order by observation_year) as prior_pct
    from {{ ref('fct_internet') }}
)
select country_code, observation_year, internet_pct, is_observed,
       internet_pct - prior_pct as change_pp
from history
