with counts as (
select (select count(*) from {{ ref('observations') }}) as source_count,
       (select count(*) from {{ ref('fct_internet') }}) as fact_count
)
select * from counts where source_count <> fact_count or source_count <> 208
