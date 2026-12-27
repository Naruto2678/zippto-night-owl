CREATE TABLE raw AS SELECT * FROM read_csv('data/raw/orders.csv', types={'created_at':'VARCHAR'});
CREATE TABLE s1 AS SELECT * REPLACE (CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
 WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
 WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram' ELSE 'Hyderabad' END AS city),
 CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)
  + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts FROM raw;
CREATE TABLE s2 AS SELECT * FROM s1 QUALIFY row_number() OVER (PARTITION BY order_id,status ORDER BY source_system)=1;
CREATE TABLE s3 AS SELECT * FROM s2 WHERE NOT is_test;
CREATE TABLE orders AS
WITH r AS (SELECT regexp_replace(order_id,'-R$','') order_id, -sum(gmv) refund FROM s3 WHERE status='REFUNDED' GROUP BY 1)
SELECT o.order_id,o.customer_id,o.store_id,o.city,o.ts,o.gmv,o.discount,o.delivery_fee,coalesce(r.refund,0) refund,
 o.delivered_minutes<=o.promised_minutes on_time, hour(o.ts) hr, o.ts>=TIMESTAMP '2026-09-28' post,
 CASE WHEN hour(o.ts)<4 THEN 'night' ELSE 'day' END period,
 CASE WHEN hour(o.ts)<4 THEN '00-04' WHEN hour(o.ts)<8 THEN '04-08' WHEN hour(o.ts)<12 THEN '08-12'
  WHEN hour(o.ts)<18 THEN '12-18' WHEN hour(o.ts)<22 THEN '18-22' ELSE '22-24' END band,
 date_trunc('week',o.ts)::DATE AS week, e.experiment_group grp,
 .22*(o.gmv-o.discount)+o.delivery_fee-c.rider_cost_per_order-7 cm_var
FROM s3 o LEFT JOIN r USING(order_id)
LEFT JOIN read_csv('data/raw/cost_rider_by_hour.csv') c ON c.hour=hour(o.ts)
LEFT JOIN read_csv('data/raw/experiment_assignment.csv') e USING(customer_id)
WHERE o.status='DELIVERED';
-- night store cost: every night-enabled store, every night since launch (incl. empty nights)
CREATE TABLE store_cost AS SELECT city, count(*)*56*2300.0 cost FROM read_csv('data/raw/stores.csv') WHERE night_enabled GROUP BY 1;
