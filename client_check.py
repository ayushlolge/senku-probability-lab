"""Replay a real lesson with a minimal DOM in Node. Layout and audio require a browser."""
import json, subprocess,re
from pathlib import Path
from test_lesson import Lesson, request, rule
s=Lesson()
views=[s.public()]
events=[dict(type='run',value=''),rule('fp'),dict(type='confirm'),dict(type='change',value='')]
for e in events:views.append(s.apply(request(views[-1],e)))
js="""const assert=require('node:assert/strict'), window={}, innerWidth=1200
class Element{
 constructor(){this.children=[];this.value=''}
 set id(k){ids[k]=this}
 setAttribute(){}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(){this.children=[]}
 querySelector(tag){return this.children.find(c=>c.tag===tag)}
}
const ids={}, document={getElementById:k=>ids[k],createElement:t=>Object.assign(new Element(),{tag:t}),querySelectorAll:()=>[],querySelector:()=>new Element()}
for(const id of """+json.dumps(re.findall(' id="([^"]+)"',Path('web/index.html').read_text('utf8')))+""")ids[id]=new Element()
const states="""+json.dumps(views)+""", events="""+json.dumps(events)+"""
const fetch=async (u,opt)=>{if(opt.body)assert.deepEqual(JSON.parse(opt.body).event,events.shift());return {ok:true,status:200,json:async()=>states.shift()}}
"""+Path('web/app.js').read_text('utf8')+"""
const tick=()=>new Promise(r=>setImmediate(r))
;(async()=>{await tick()
assert.equal(state.phase,'predict')
actions.onsubmit({preventDefault(){}});await tick()
assert.equal(state.phase,'construct')
for(const key of ['tp','fp','part','fp'])ids[key].onclick()
actions.children.at(-1).onclick();await tick()
assert.equal(state.phase,'clarify')
actions.children[0].onclick();await tick()
assert.equal(state.phase,'contrast')
actions.onsubmit({preventDefault(){}});await tick()
assert.equal(state.phase,'review')
assert.equal(actions.children[2].children[3].children.length,198)
assert.equal(events.length,0);console.log('Client event replay passed')})()
"""
subprocess.run(['node'],input=js.encode(),check=True)
