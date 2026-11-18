# -*- coding: utf-8 -*-
from pathlib import Path
import json, hashlib, re
from datetime import datetime
root=Path(__file__).resolve().parents[1]
p=next(x for x in (root/'deliverables/submission_formal_20261016').iterdir() if x.is_dir() and x.name.startswith('ZY'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
check=json.loads((p.parent/'报告保持原样校验.json').read_text(encoding='utf-8'))
for name,digest in check['unchanged_reports'].items():
    assert sha(p/'课程设计报告'/name)==digest,name
records=json.loads((p/'演示样例/样例来源与实测输出.json').read_text(encoding='utf-8'))
for row in records['samples']:
    assert sha(p/'演示样例'/row['file'])==row['sha256']==sha(root/row['original_path'])
assert len(records['samples'])==8
missing=[]
for f in p.rglob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
        if ':' in link or link.startswith('#'):continue
        link=link.split('#')[0].strip('<>')
        if link and not (f.parent/link).exists():missing.append((str(f.relative_to(p)),link))
assert not missing,missing
page=(p/'演示样例/图片预览.html').read_text(encoding='utf-8')
assert len(re.findall('<img ',page))==8
for src in re.findall(r'<img src="([^"]+)"',page):assert (p/'演示样例'/src).exists()
manifest=p/'交付文件校验清单.json'
data=json.loads(manifest.read_text(encoding='utf-8'))
data['updated_at']=datetime.now().astimezone().isoformat()
data['update_note']='Direct folder update: confirmed contributions and eight demonstration samples. Reports preserved; no archive produced.'
data['reports_preserved_sha256']=check['unchanged_reports']
data['files']={f.relative_to(p).as_posix():sha(f) for f in sorted(p.rglob('*')) if f.is_file() and f!=manifest}
manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for name,digest in data['files'].items():assert sha(p/name)==digest
print(json.dumps({'checked_files':len(data['files']),'samples_verified':8,'reports_unchanged':4,'broken_markdown_links':len(missing),'archive_created':False}))
