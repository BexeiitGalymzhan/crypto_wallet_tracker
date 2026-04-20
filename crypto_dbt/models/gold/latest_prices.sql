select * 
from {{ref("market_data")}}
where fetched_at = (select max(fetched_at) from {{ref("market_data")}})