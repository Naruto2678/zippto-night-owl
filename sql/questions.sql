-- Q1
SELECT count(*) delivered FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) net_gmv FROM orders WHERE post GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg((period='night')::INT),2) night_share_pct FROM orders WHERE post;
-- Q4
SELECT period, round(avg(gmv),2) aov FROM orders WHERE post GROUP BY 1;
-- Q5
SELECT period, round(100*avg(on_time::INT),2) on_time_pct FROM orders WHERE post GROUP BY 1;
-- Q6
SELECT period, round((sum(cm_var)-CASE WHEN period='night' THEN (SELECT sum(cost) FROM store_cost) ELSE 0 END)/count(*),2) cm_per_order FROM orders WHERE post GROUP BY period;
-- Q7
SELECT city, round((sum(cm_var)-any_value(s.cost))/count(*),2) night_cm FROM orders JOIN store_cost s USING(city) WHERE post AND period='night' GROUP BY 1 ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::INT),2) repeat_pct FROM (SELECT customer_id,count(*) n FROM orders WHERE post AND period='night' GROUP BY 1);
-- Q9
SELECT period, round(100*sum(refund)/sum(gmv),3) refund_pct FROM orders WHERE post GROUP BY 1;
-- Q10
SELECT (SELECT count(*) FROM s1)-(SELECT count(*) FROM s2) duplicates_removed;
-- Q11
SELECT count(*) utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH u AS (SELECT a.customer_id, a.experiment_group g, count(o.order_id) n FROM read_csv('data/raw/experiment_assignment.csv') a
 LEFT JOIN orders o ON o.customer_id=a.customer_id AND o.post AND o.period='night' GROUP BY 1,2),
m AS (SELECT avg(n) FILTER (g='free_delivery') free, avg(n) FILTER (g='control') ctrl FROM u)
SELECT round(free,4) free, round(ctrl,4) control, round(100*(free/ctrl-1),2) lift_pct FROM m;
