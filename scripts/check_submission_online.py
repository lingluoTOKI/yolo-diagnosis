"""Read-only public deployment checks, without uploads or configuration changes."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import json, subprocess

root=Path(__file__).resolve().parents[1]
base='https://lingluo-toki.top'
results={}
for route in ['/', '/api/health', '/api/access']:
    command=['curl.exe','--max-time','20','--silent','--show-error',base+route,'--write-out','\n%{http_code}']
    completed=subprocess.run(command,capture_output=True,text=True,encoding='utf-8')
    body, _, code=completed.stdout.rpartition('\n')
    item={'http_status':code,'exit_code':completed.returncode}
    if route != '/' and code=='200':
        response=json.loads(body)
        if route=='/api/health':
            item['response']={k:response.get(k) for k in ['status','model_error','history_ready','history_error','llm_enabled']}
            item['response']['model']={k:response.get('model',{}).get(k) for k in ['runtime','providers','image_size']}
        else: item['response']=response
    results[route]=item
record={'checked_at':datetime.now(timezone(timedelta(hours=8))).isoformat(),'base_url':base,'method':'Read-only HTTPS GET via curl; no image upload, deletion or chat request','results':results}
(root/'docs/evidence/submission_online_check.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=True))
