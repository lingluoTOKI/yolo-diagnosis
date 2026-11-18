# -*- coding: utf-8 -*-
"""Add eight original demonstration images to the user-edited submission folder."""
from pathlib import Path
import sys, hashlib, json, shutil, csv, html
from datetime import datetime, timezone, timedelta
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
target=root/'deliverables/submission_formal_20261016/ZY0302308_基于YOLO与大语言模型的眼科图像分类辅助诊断系统_欧阳宸230722105_汪晓蕾231613212'
sys.path.insert(0,str(target))
from PIL import Image
from src.server.onnx_classifier import OnnxClassifier

expected={
'技术方案设计报告.docx':'8bd75aa8223f78ca469768e8cad3458c324ca7b002d05d442f59ee69deadafc6',
'模型分析报告.docx':'9e7ccf3bb0b1dc40e4cced7cdb67fb9b77afe3d8670def1866411e3d5f16bc23',
'实验分析报告.docx':'43b06743d2477ed6f3d41b8e7f233695440fc105f5af81060b2ba267199fadc6',
'文献分析报告.docx':'470e46449a89e6fe07714c7433100e315408fca52ec6541f25d5c7622562a224'}
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,h in expected.items(): assert digest(target/'课程设计报告'/name)==h, 'Report changed: '+name
model=OnnxClassifier(target/'models/server/best512.onnx')
dest=target/'演示样例'; (dest/'图片').mkdir(parents=True,exist_ok=True)
labels={'A':'年龄相关性黄斑变性','C':'白内障','D':'糖尿病视网膜病变','G':'青光眼','H':'高血压性视网膜病变','M':'近视性黄斑病变','N':'正常','O':'其他'}
rows=[]
names=dict(zip(labels, ['AMD','Cataract','Diabetic Retinopathy','Glaucoma','Hypertensive Retinopathy','Myopia','Normal','Other']))
for i,(code,label) in enumerate(labels.items(),1):
    for src in sorted(p for p in (root/'data/val'/code).iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.png'}):
        candidate=model.predict_file(src)
        if candidate.success and candidate.disease==names[code]:
            break
    else:
        raise RuntimeError('No matching demonstration image for '+code)
    name=f'{i:02}_{code}{src.suffix.lower()}'
    image=Image.open(src)
    image.verify()
    image=Image.open(src)
    result=model.predict_file(src)
    assert result.success,result.error
    shutil.copy2(src,dest/'图片'/name)
    assert digest(src)==digest(dest/'图片'/name)
    rows.append({'file':'图片/'+name,'original_path':src.relative_to(root).as_posix(),'directory_code':code,'directory_label':label,'width':image.width,'height':image.height,'sha256':digest(src),'prediction':result.disease,'probability':result.confidence,'probabilities':result.probabilities})
record={'created_at':datetime.now(timezone(timedelta(hours=8))).isoformat(),'selection':'Each validation class: first filename in sorted order whose prediction matches its directory label; selected demonstration cases, not an unbiased evaluation.','scope':'Course demonstration only; directory labels are not new clinical verification.','model_path':'models/server/best512.onnx','model_sha256':digest(target/'models/server/best512.onnx'),'runtime':model.model_info(),'samples':rows}
# Avoid machine-specific absolute paths in the public record.
record['runtime']['weight_path']=record['model_path']
(dest/'样例来源与实测输出.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
with (dest/'样例清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['样例文件','原目录类别','原目录类别说明','实测预测','模型概率','宽','高','SHA256','原相对路径'])
    for r in rows:writer.writerow([r['file'],r['directory_code'],r['directory_label'],r['prediction'],f"{r['probability']:.6f}",r['width'],r['height'],r['sha256'],r['original_path']])
cards=''.join(f'<article><a href="{r["file"]}" target="_blank"><img src="{r["file"]}" alt="样例{r["directory_code"]}"></a><h2>{Path(r["file"]).name}</h2><p>原目录：{html.escape(r["directory_label"])}</p><p>本次模型输出：{html.escape(r["prediction"])}，{r["probability"]:.1%}</p><a href="{r["file"]}" download>保存图片</a></article>' for r in rows)
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>眼科系统演示图片</title><style>body{font-family:"Microsoft YaHei",sans-serif;background:#f3f6f8;color:#203240;max-width:1200px;margin:auto;padding:24px;line-height:1.7}h1{font-size:26px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:20px}article{background:white;border:1px solid #d8e2e8;border-radius:12px;padding:16px}img{width:100%;aspect-ratio:1;object-fit:contain;background:#101010}h2{font-size:18px;margin:8px 0}p{margin:6px 0}a{color:#126b83}</style><h1>眼科图像分类系统演示样例</h1><p>先打开 <a href="https://lingluo-toki.top/" target="_blank">在线作品</a>，再从本文件夹的“图片”子目录选择JPG上传。单图建议从01_A.jpg开始；批量选择全部八张。</p><p>此页为离线图片预览，不执行分类。图片按原验证目录八类各选一张预测与目录标签一致的演示用例；下方为本次随包ONNX模型的实际输出，目录标签与模型预测可能不同。模型概率不是诊断准确率。</p><main>'''+cards+'</main><p>完整步骤见“演示说明.md”；来源与哈希见“样例清单.csv”。本页不需联网加载字体、脚本或图片。</p></html>'
(dest/'图片预览.html').write_text(page,encoding='utf-8')
for name,h in expected.items():assert digest(target/'课程设计报告'/name)==h
(root/'deliverables/submission_formal_20261016/报告保持原样校验.json').write_text(json.dumps({'checked_at':record['created_at'],'unchanged_reports':expected,'sample_count':len(rows),'image_bytes':sum((dest/r['file']).stat().st_size for r in rows)},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'samples':len(rows),'predictions':[(r['directory_code'],r['prediction'],round(r['probability'],4)) for r in rows],'reports_unchanged':True},ensure_ascii=True))
