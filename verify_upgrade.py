"""Verify runtime identity and all fixed ownership replay predictions."""
import json
from build_upgrade import ROOT,OUT,evidence,render,sha
seals=json.loads((ROOT/'experiments/source-audit-v2/original-file-seals.json').read_text())
for row in seals['files']:assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
manifest=json.loads((OUT/'manifest.json').read_text())['files'];assert set(manifest)=={str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file() and p!=OUT/'manifest.json'}
for n,h in manifest.items():assert sha((OUT/n).read_bytes())==h,n
raw=(OUT/'evidence.json').read_bytes();d=json.loads(raw);assert d==evidence();assert (OUT/'index.html').read_text()==render(raw);assert (OUT/'review.js').read_bytes()==(ROOT/'ui-src/review.js').read_bytes()
assert len(d['cases'])==108 and len({c['id'] for c in d['cases']})==108;assert len(d['ownership'])==540 and len({(r['case_id'],r['scenario']) for r in d['ownership']})==540
original={(r['case_id'],r['scenario']):r for r in json.loads((ROOT/'results/ownership.json').read_text())};labels={c['id']:c['label'] for c in d['cases']}
for row in d['ownership']:
 source=original[row['case_id'],row['scenario']];assert row['original_publishers']==source['original_publishers'] and row['assumed_publishers']==source['assumed_publishers'] and source['new_model_calls']==0
 for m,p in row['predictions'].items():assert p==source['decisions'][m]['prediction'] and type(p) is int and 0<=p<=3
rows=[r for r in d['ownership'] if r['scenario']=='declared' and r['split']=='reserved'];assert len(rows)==72
for method,expected in [('publisher_coalition',22),('single_source',29),('url_coalition_matched',15)]:
 assert sum(labels[r['case_id']]['answerable'] and r['predictions'][method]==labels[r['case_id']]['gold_identity'] for r in rows)==40
 assert sum(not labels[r['case_id']]['answerable'] and r['predictions'][method]==3 for r in rows)==expected
reserved=json.loads((ROOT/'results/reserved/decisions.json').read_text());blockers=[r for r in reserved if labels[r['id']]['condition'] in ['explicit_blocker','passive_blocker','false_safety']];assert len(blockers)==24 and all(r['decisions']['native_context']['prediction']==labels[r['id']]['gold_identity'] for r in blockers)
assert d['primary']['status']=='missed'
print(f'Validated {len(manifest)+1} release files, 108 cases, 1620 replay predictions, 24 no-opportunity blocker outcomes and {len(seals["files"])} original seals.')
