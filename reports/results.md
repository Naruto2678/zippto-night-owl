# Results
## Cleaning row counts
- raw: 340249
- s2: 336547
- s3: 335647
- orders: 316981
- non-canonical city rows: 102359

## Q1
```
 delivered
    316981
```
```sql
SELECT count(*) delivered FROM orders;
```

## Q2
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
```sql
SELECT city, round(sum(gmv-refund),2) net_gmv FROM orders WHERE post GROUP BY 1 ORDER BY 2 DESC;
```

## Q3
```
 night_share_pct
           16.89
```
```sql
SELECT round(100*avg((period='night')::INT),2) night_share_pct FROM orders WHERE post;
```

## Q4
```
period    aov
   day 575.30
 night 475.08
```
```sql
SELECT period, round(avg(gmv),2) aov FROM orders WHERE post GROUP BY 1;
```

## Q5
```
period  on_time_pct
 night        80.31
   day        66.58
```
```sql
SELECT period, round(100*avg(on_time::INT),2) on_time_pct FROM orders WHERE post GROUP BY 1;
```

## Q6
```
period  cm_per_order
   day         97.17
 night        -21.52
```
```sql
SELECT period, round((sum(cm_var)-CASE WHEN period='night' THEN (SELECT sum(cost) FROM store_cost) ELSE 0 END)/count(*),2) cm_per_order FROM orders WHERE post GROUP BY period;
```

## Q7
```
     city  night_cm
Hyderabad    -52.14
 Gurugram    -50.65
   Mumbai     -9.41
Bengaluru     -1.77
```
```sql
SELECT city, round((sum(cm_var)-any_value(s.cost))/count(*),2) night_cm FROM orders JOIN store_cost s USING(city) WHERE post AND period='night' GROUP BY 1 ORDER BY 2;
```

## Q8
```
 repeat_pct
      85.72
```
```sql
SELECT round(100*avg((n>=2)::INT),2) repeat_pct FROM (SELECT customer_id,count(*) n FROM orders WHERE post AND period='night' GROUP BY 1);
```

## Q9
```
period  refund_pct
 night       2.719
   day       1.810
```
```sql
SELECT period, round(100*sum(refund)/sum(gmv),3) refund_pct FROM orders WHERE post GROUP BY 1;
```

## Q10
```
 duplicates_removed
               3702
```
```sql
SELECT (SELECT count(*) FROM s1)-(SELECT count(*) FROM s2) duplicates_removed;
```

## Q11
```
 utc_rows
   102224
```
```sql
SELECT count(*) utc_rows FROM raw WHERE created_at LIKE '%Z';
```

## Q12
```
  free  control  lift_pct
0.7467   0.6501     14.85
```
```sql
WITH u AS (SELECT a.customer_id, a.experiment_group g, count(o.order_id) n FROM read_csv('data/raw/experiment_assignment.csv') a
 LEFT JOIN orders o ON o.customer_id=a.customer_id AND o.post AND o.period='night' GROUP BY 1,2),
m AS (SELECT avg(n) FILTER (g='free_delivery') free, avg(n) FILTER (g='control') ctrl FROM u)
SELECT round(free,4) free, round(ctrl,4) control, round(100*(free/ctrl-1),2) lift_pct FROM m;
```

## CM by hour band (city-average store cost) 
```
 band       cm
00-04 -21.5218
04-08  98.4446
08-12  97.4766
12-18  98.4163
18-22  97.7745
22-24  90.0227
```

## Night CM if refunds also deducted
```
      cm
-34.4379
```

## Experiment (95% CI)
```
                          metric     free  control     diff       lo       hi      p
                night conversion   0.2153   0.2118   0.0035  -0.0043   0.0114 0.3773
               night orders/user   0.7467   0.6501   0.0966   0.0670   0.1262 0.0000
        night CM/user (ex store)  27.8211  40.2984 -12.4774 -14.1554 -10.7993 0.0000
          all CM/user (ex store) 364.3706 371.8357  -7.4650 -13.7720  -1.1580 0.0204
                 all orders/user   4.2006   4.0714   0.1292   0.0635   0.1949 0.0001
         day orders/user (bonus)   3.4539   3.4213   0.0326  -0.0260   0.0912 0.2752
PRE-launch orders/user (balance)   3.4076   3.4141  -0.0065  -0.0648   0.0517 0.8257
                       night AOV 475.5359 474.5427   0.9932  -4.2070   6.1935 0.7081
```

Sample ratio test p=0.339; free=21098, control=20902
City balance p=0.492

## Weekly night-order lift % (novelty)
```
 week  lift_pct      lo      hi
    1   36.5735 28.0161 45.1309
    2   27.1882 18.8981 35.4783
    3   12.0466  4.2907 19.8024
    4   14.4234  6.4706 22.3763
    5   10.1906  2.3130 18.0682
    6   12.5093  4.6777 20.3409
    7    7.4668 -0.3733 15.3070
    8   -0.0289 -7.4975  7.4398
```

## 4-week night forecast, weekly totals (14-day backtest MAPE 3.7%)
```
     index  orders
2026-11-23  3570.0
2026-11-30  3570.0
2026-12-07  3570.0
2026-12-14  3570.0
```