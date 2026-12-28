select * from {{ ref('mart_coverage') }}
where expected_countries <> 8
   or observed_countries + missing_countries <> expected_countries
