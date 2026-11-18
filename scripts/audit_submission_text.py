"""Inspect archived Python syntax and links in the reviewed submission guides."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import ast, json, re, posixpath, warnings

root=Path(__file__).resolve().parents[1]
archive=next((root/'deliverables/submission_formal_20261016').glob('*.zip'))
errors=[]; links=[]; count=0
with ZipFile(archive) as z:
    names=set(z.namelist())
    for name in names:
        if name.endswith('.py'):
            count+=1
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore')
                    ast.parse(z.read(name),filename=name)
            except SyntaxError as e: errors.append({'file':name,'line':e.lineno,'error':e.msg})
        if name.endswith('.md') and ('/docs/guide/' in name or len(PurePosixPath(name).parts)==2):
            text=z.read(name).decode('utf-8-sig')
            for target in re.findall(r'\]\(([^)]+)\)',text):
                if '://' in target or target.startswith('#'):continue
                dest=posixpath.normpath(posixpath.join(posixpath.dirname(name),target.split('#')[0]))
                if dest not in names and dest+'/' not in names:links.append({'file':name,'target':target})
result={'python_files_parsed':count,'syntax_errors':errors,'broken_reviewed_markdown_links':links}
(archive.parent/'文本与源码检查结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=True))
assert not errors and not links
