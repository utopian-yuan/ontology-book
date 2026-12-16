import json
from datetime import date
from pathlib import Path
from examples.shared.case.answer_baseline import effective_procedures

source = Path('examples/shared/case/records.json')
records = json.loads(source.read_text(encoding='utf-8'))
for revision in records['document_revisions']:
    if revision['id'] == 'PROC-07@r2':
        revision['effective_until'] = '2026-03-05'
print(effective_procedures(records, 'EQ-17', date(2026, 3, 5)))
