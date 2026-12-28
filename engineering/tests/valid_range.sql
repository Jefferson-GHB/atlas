select * from {{ ref('fct_internet') }}
where internet_pct < 0 or internet_pct > 100
   or observation_year not between 2000 and 2025
