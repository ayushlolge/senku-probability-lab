"""Run the actual UI against a recorded Python lesson using a temporary Chrome profile."""
import json
import subprocess
import tempfile
import sys
from pathlib import Path
from test_lesson import Lesson, request, rule

chrome=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
lesson=Lesson()
views=[lesson.public()]
events=[dict(type='run',value=''),rule('fp'),dict(type='confirm'),dict(type='change',value='')]
for event in events:
    views.append(lesson.apply(request(views[-1],event)))
web=Path(__file__).parent/'web'
html=(web/'index.html').read_text('utf8')
html=html.replace('<link rel="stylesheet" href="/style.css">','<style>'+(web/'style.css').read_text('utf8')+'</style>').replace('<script defer src="/app.js"></script>','')
js='const states='+json.dumps(views)+', events='+json.dumps(events)+r""";
window.fetch=async (url,options)=>{
 if(url==='/api/turns'){
   const got=JSON.parse(options.body).event, expected=events.shift()
   if(Object.keys(expected).some(k=>JSON.stringify(got[k])!==JSON.stringify(expected[k])))throw Error('incorrect event')
 }
 return {ok:true,status:200,json:async()=>states.shift()}
}
"""+(web/'app.js').read_text('utf8')+r"""
const pause=()=>new Promise(done=>setTimeout(done,30))
async function check(){
 for(const id of ['.go','#tp','#fp','#part','#fp','.go','.go','.go']){
   await pause()
   if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow')
   const b=document.querySelector(id)
   if(!b||b.disabled)throw Error('control '+id)
   b.click()
 }
 await pause()
 if(!document.querySelector('.solution')?.textContent.includes('1/3')||states.length||events.length)throw Error('unexpected finish')
 document.body.setAttribute('data-check','passed')
}
check().catch(e=>document.body.setAttribute('data-check',String(e)))
"""
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
    page=Path(temp)/'check.html'
    page.write_text(html.replace('</body>', '<script>'+js+'</script></body>'),encoding='utf8')
    for size in ['1280,900','360,820']:
        out=subprocess.run([str(chrome),'--headless','--disable-gpu','--no-first-run','--no-default-browser-check',
                            '--user-data-dir='+temp+'/profile','--window-size='+size,'--virtual-time-budget=3000',
                            '--dump-dom',page.as_uri()],capture_output=True,timeout=16)
        if b'data-check="passed"' not in out.stdout:
            print(out.stderr[-450:],out.stdout.partition(b'<body')[2][:180])
            raise SystemExit(1)
        print(size,'passed')
