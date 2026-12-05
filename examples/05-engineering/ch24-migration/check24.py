import sqlite3

sql = """
WITH d(row_id,src,id,ver,issued,beg,fin,n,u) AS (
 VALUES
 ('A','O','7','r1','2026-06-01',
  '2026-06-01','2026-07-01',1000,'B'),
 ('B','M','7','r1','2026-06-01',
  '2026-06-01','2026-06-10',1,'kB'),
 ('C','M','7','r2','2026-06-08',
  '2026-06-10','2026-07-01',2,'kB')
), unit_map(u,factor) AS (
 VALUES ('B',1),('kB',1000),('KiB',1024)
), converted AS (
 SELECT d.*, n*factor AS bytes
 FROM d LEFT JOIN unit_map USING(u)
)
SELECT row_id,src||'/'||id||'/'||ver,bytes,
 CASE
  WHEN :day<beg OR :day>=fin THEN '排除日期'
  WHEN bytes>:cap THEN '排除大小'
  WHEN beg IS NULL OR fin IS NULL THEN '待核日期'
  WHEN bytes IS NULL THEN '待核单位'
  ELSE '命中'
 END AS result
FROM converted
WHERE src=:src AND id=:id
ORDER BY row_id;
"""
params = dict(src='M', id='7',
              day='2026-06-10', cap=2000)
db = sqlite3.connect(':memory:')
for row in db.execute(sql, params):
    print(row)
