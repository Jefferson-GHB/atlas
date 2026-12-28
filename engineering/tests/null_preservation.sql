select s.country_code, s.observation_year from {{ ref('stg_internet') }} s
join {{ ref('fct_internet') }} f using (country_code, observation_year)
where s.internet_pct is distinct from f.internet_pct
