-- B. Independent SQLite calculation on FB-1, not a general customer database.
-- A service query passes a customer key. A follow-up query passes a project.
-- The exercise has one confirmed cause and one applicable release per issue.
WITH eligible AS (
  SELECT f.id AS feedback, f.environment, f.project, m.step, v.product,
         v.build AS required, v.at AS published, x.old_build
  FROM source AS f
  JOIN source AS s ON s.source='service' AND s.account=f.account
        AND s.project=f.project AND s.environment=f.environment AND s.until>:as_of
  JOIN source AS c ON c.source='cause' AND c.ref=f.id AND c.result='defect' AND c.project=f.project
  JOIN source AS m ON m.source='material' AND m.id=c.evidence AND m.ref=f.id
        AND m.evidenceRevision=c.evidenceRevision
  JOIN source AS t ON t.source='work' AND t.project=c.project AND t.issue=c.issue
        AND ((t.relation='跟踪缺陷' AND coalesce(t.subject,'ticket')='ticket')
          OR (t.relation='被工单跟踪' AND t.subject='issue'))
  JOIN source AS k ON k.source='link' AND k.ticket=t.id AND k.ref=f.id
        AND k.project=f.project AND k.result='linked'
  JOIN source AS v ON v.source='release' AND v.project=f.project AND v.issue=c.issue
  JOIN source AS x ON x.source='mapping' AND x.project=v.project AND x.product=v.product
        AND x.new_build=v.build AND v.version='V2.1'
  WHERE f.source='desk' AND
       ((:account IS NOT NULL AND f.account=:account) OR
        (:project IS NOT NULL AND f.project=:project AND s.role='production'))
), ranked AS (
  SELECT *, dense_rank() OVER (PARTITION BY source, environment, product ORDER BY at DESC) AS n
    FROM source WHERE source='inventory' OR (source='install' AND result='ok')
), tests AS (
  SELECT a.feedback, a.environment, a.required, a.published, a.old_build, i.build, i.at, n.active,
         h.result AS test, h.at AS tested
  FROM eligible a
  LEFT JOIN ranked i ON i.source='install' AND i.n=1 AND i.environment=a.environment
        AND i.product=a.product
  LEFT JOIN ranked n ON n.source='inventory' AND n.n=1 AND n.environment=i.environment
        AND n.product=i.product AND n.active=i.id AND n.at>=i.at
  LEFT JOIN source h ON h.source='retest' AND h.ref=a.feedback AND h.deployment=i.id
        AND h.environment=a.environment AND h.build=i.build AND h.step=a.step AND h.at>i.at
        AND (h.actor='customer' OR (:allow_support=1 AND h.actor='support'))
)
SELECT feedback, environment,
       CASE WHEN active IS NULL THEN 'deployment_unknown'
            WHEN build=old_build THEN 'older'
            WHEN build<>required OR at<published THEN 'manual'
            WHEN test='pass' THEN 'verified'
            WHEN test='fail' THEN 'retest_failed'
            ELSE 'installed' END AS status
FROM tests ORDER BY feedback, tested DESC;
