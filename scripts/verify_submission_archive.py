"""Read-only archive integrity, report identity and sensitive-file checks."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import hashlib, json, re, argparse
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--archive', type=Path)
args=parser.parse_args()
archive=args.archive.resolve() if args.archive else next((root/'deliverables/submission_candidate_20261015').glob('*.zip'))
out=archive.parent
reports=root/'deliverables/course_design/final_academic_integrated/目录修复版'
issues=[]
toc={}
with ZipFile(archive) as z:
    assert z.testzip() is None
    files=[n for n in z.namelist() if not n.endswith('/')]
    manifest_name=next(n for n in files if n.endswith('/交付文件校验清单.json'))
    manifest=json.loads(z.read(manifest_name))
    prefix=manifest_name.rsplit('/',1)[0]+'/'
    for rel, digest in manifest['files'].items():
        assert hashlib.sha256(z.read(prefix+rel)).hexdigest()==digest,rel
    for n in files:
        rel=n[len(prefix):]
        p=Path(rel)
        if p.name in {'saved_api_key.txt','app_config.json','system_config.json','.env'} or p.suffix.lower() in {'.pem','.key','.pyc','.pyo','.lnk'} or any(v in {'.venv','venv','site-packages','node_modules','__pycache__','.git','runtime'} for v in p.parts) or p.parts[0] in {'data','medical_images'}:
            issues.append({'file':rel,'issue':'excluded file found'})
        if p.suffix.lower() in {'.py','.json','.ipynb','.md','.txt','.yaml','.yml','.html','.js','.ps1','.sh','.cfg','.ini'}:
            text=z.read(n).decode('utf-8',errors='replace')
            if re.search(r'(?<![\w-])sk-[A-Za-z0-9_-]{24,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',text):
                issues.append({'file':rel,'issue':'potential credential; content withheld'})
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    for report in reports.glob('*.docx'):
        if report.name.startswith('~$'): continue
        data=z.read(prefix+'课程设计报告/'+report.name)
        assert hashlib.sha256(data).digest()==hashlib.sha256(report.read_bytes()).digest()
        with ZipFile(BytesIO(data)) as d:
            xml=ET.fromstring(d.read('word/document.xml'))
        entries=[e for e in xml.findall('.//w:hyperlink',ns) if e.get('{'+ns['w']+'}anchor','').startswith('_Toc')]
        assert len(entries)>15
        toc[report.name]=len(entries)
result={'archive':archive.name,'bytes':archive.stat().st_size,'files':len(files),'crc_passed':True,'manifest_hashes_passed':True,'reports_match':True,'toc_entries':toc,'issues':issues,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'scope':'Archive checks only; not clean-environment or hardware acceptance.'}
(out/'打包检查结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=True,indent=2))
assert not issues, 'Review flagged paths before distribution'
