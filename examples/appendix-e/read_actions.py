import json
from pathlib import Path

source = Path('examples/04-applications/ch19-agent/results.json')
report = json.loads(source.read_text(encoding='utf-8'))
wanted = {
    'source_retracted_before_action', 'approved_action', 'retry_same_request',
    'retry_after_source_retraction', 'retry_changed_request',
}
for row in report['audit']:
    if row['scenario'] in wanted:
        print(row['scenario'], row['outcome'],
              row['task_id'], row['tasks_after'])
