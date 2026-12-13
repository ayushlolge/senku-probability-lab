const $ = id => document.getElementById(id)
const names = {tp:'Detected fraud', fp:'False alert', fn:'Missed fraud', tn:'Legitimate · no alert'}
const phases = {predict:'01  /  Predict', construct:'02  /  Construct', calculate:'03  /  Calculate', clarify:'03  /  Confirm', contrast:'04  /  Compare', review:'Review',predict_prior:'05  /  New population',explore:'06  /  Explore'}
let state, draft, role='pool', busy=false, sound=false, pending=null
const actions=$('actions')
const speakable='speechSynthesis' in window
function stop(){ if(speakable) speechSynthesis.cancel(); $('stop').hidden=true }
function speak(){
  stop()
  if(!speakable||!state)return
  const message=new SpeechSynthesisUtterance(state.turn+' '+state.result)
  message.lang='en-IN'
  message.onend=message.onerror=()=>{$('stop').hidden=true}
  $('stop').hidden=false
  speechSynthesis.speak(message)
}
$('sound').hidden=$('repeat').hidden=!speakable
$('sound').onclick=()=>{
  sound=!sound
  $('sound').textContent=sound?'Sound on':'Sound off'
  $('sound').setAttribute('aria-pressed',sound)
  if(sound)speak();else stop()
}
$('stop').onclick=stop
$('repeat').onclick=speak
$('help').onclick=()=>send({type:'help'})
function button(parent,text,fn,style){
  const b=document.createElement('button')
  b.type='button'
  b.className=style||''
  b.textContent=text
  b.onclick=fn
  parent.append(b)
  return b
}
function labelFor(key){return draft[key].map(k=>names[k]).join(' + ')||'Select groups on the board'}
function paint(){
  const edit=state.phase==='construct'
  const selected=edit?draft[role]:state.focus
  for(const key of Object.keys(names)){
    const b=$(key)
    if(!b)continue
    b.setAttribute('aria-pressed',selected.includes(key))
    if(edit)b.querySelector('em').textContent=[draft.part.includes(key)?'Top':'',draft.pool.includes(key)?'Bottom':''].filter(Boolean).join(' + ')
  }
  if(edit){
    for(const key of ['pool','part']){
      $(key).setAttribute('aria-pressed',key===role)
      $(key).querySelector('span').textContent=labelFor(key)
    }
    $('hint').textContent='Tap groups to add or remove them from the '+(role==='pool'?'bottom':'top')+' of your fraction.'
  }
}
function makeGroups(){
  const target=$('groups')
  target.replaceChildren()
  for(const key of Object.keys(names)){
    const b=button(target,names[key],()=>{
      if(state.phase!=='construct'){
        $('hint').textContent=names[key]+' · '+state.counts[key].toLocaleString('en-US')+' payments'
        return
      }
      $('error').textContent=''
      draft[role]=draft[role].includes(key)?draft[role].filter(x=>x!==key):draft[role].concat(key)
      paint()
    })
    b.id=key
    const n=document.createElement('b')
    n.textContent=state.counts[key].toLocaleString('en-US')
    const badge=document.createElement('em')
    if(state.before)badge.textContent='Previously '+state.before[key].toLocaleString('en-US')
    b.append(n,badge)
  }
}
function slot(key,text){
  const b=button(actions,text,()=>{role=key;paint()},'slot')
  b.id=key
  b.append(document.createElement('span'))
}
function entry(label,type,cta){
  const l=document.createElement('label')
  l.textContent=label
  const input=document.createElement('input')
  input.id='value'
  input.placeholder='Fraction, decimal or explicit %'
  input.maxLength=128
  input.autocomplete='off'
  l.append(input)
  actions.append(l)
  const b=button(actions,cta,null,'go')
  b.type='submit'
  actions.onsubmit=e=>{e.preventDefault();send({type,value:input.value.trim()})}
}
function explore(){
  const options=document.createElement('div')
  options.className='choices'
  for(const rate of [1,2,5,10]){
    const b=button(options,rate+'%',()=>send({type:'set_prior',value:rate}))
    b.setAttribute('aria-pressed',state.prevalence===rate)
    b.setAttribute('aria-label','Set fraud rate to '+rate+'%')
  }
  actions.append(options)
  for(const [name,c] of [['Original',state.before],['Current',state.counts]]){
    const legend=document.createElement('p')
    legend.className='note'
    legend.textContent=name+' · '+c.tp+' real + '+c.fp+' false'
    const bar=document.createElement('div')
    bar.className='mix'
    bar.setAttribute('aria-hidden','true')
    const real=document.createElement('span')
    real.style.width=(100*c.tp/(c.tp+c.fp))+'%'
    bar.append(real)
    actions.append(legend,bar)
  }
  const result=document.createElement('div')
  result.className='solution'
  result.textContent=state.result
  actions.append(result)
  button(actions,'Try again',()=>send({type:'new'}),'go')
}
function render(next,announce=true){
  stop()
  const previous=state
  state=next
  draft={part:[...(state.rule.part||[])],pool:[...(state.rule.pool||[])]}
  role='pool'
  const p=state.phase
  $('speech').textContent=state.turn
  $('stage').textContent=phases[p]
  $('status').textContent=p==='predict'?'Ready':p==='explore'?'Live':state.comparison?'Changed':'Sorted'
  const rateLabel=document.querySelector('.rates b')
  rateLabel.textContent=state.prevalence+'%'
  $('rate').textContent=state.rate+'%'
  $('frauds').textContent=state.counts?(state.counts.tp+state.counts.fn).toLocaleString('en-US'):''
  $('legit').textContent=state.counts?(state.counts.fp+state.counts.tn).toLocaleString('en-US'):''
  $('waiting').hidden=p!=='predict'
  $('groups').hidden=p==='predict'
  $('groups').replaceChildren()
  $('groups').className=previous?.phase==='predict'||state.comparison?'arrive':''
  if(state.counts)makeGroups()
  $('hint').textContent=p==='predict'?'The false alarm rate applies to legitimate payments.':state.comparison?'Only the false alarm rate changed, from 1% to 2%.':'Select a group to inspect its count.'
  $('error').textContent=''
  $('help').hidden=!state.allowed.includes('help')
  actions.replaceChildren()
  actions.onsubmit=e=>e.preventDefault()
  if(p==='predict')entry('Initial guess (optional)','run','Run detector →')
  if(p==='construct'){
    slot('part','Top · Cases of interest')
    const line=document.createElement('div')
    line.className='divider'
    actions.append(line)
    slot('pool','Bottom · Reference pool')
    button(actions,'Use this fraction →',()=>{
      if(!draft.pool.length||!draft.part.length){
        role=draft.pool.length?'part':'pool'
        paint()
        $('error').textContent='Choose at least one group for the '+(role==='part'?'top':'bottom')+'.'
        $(role).focus()
        return
      }
      send({type:'commit',...draft})
    },'go')
  }
  if(p==='clarify'){
    button(actions,'Yes, test my rule →',()=>send({type:'confirm'}),'go')
    button(actions,'I meant something else',()=>send({type:'revise'}),'secondary')
  }
  if(p==='contrast')entry('Prediction at 2% false alarms (optional)','change','Double false alarms →')
  if(p==='predict_prior')entry('Share of real alerts (optional)','predict_prior','Raise fraud to 10% →')
  if(p==='explore'){
    $('hint').textContent='The detector still catches 99% of fraud. It flags 1% of legitimate payments.'
    explore()
  }
  if(p==='calculate'){
    const note=document.createElement('p')
    note.className='note'
    note.textContent=labelFor('part')+' out of ('+labelFor('pool')+')'
    actions.append(note)
    entry('Your result','answer','Check my calculation →')
  }
  if(p==='review'){
    const result=document.createElement('div')
    result.className='solution'
    result.textContent=state.result
    const note=document.createElement('p')
    note.className='note'
    note.textContent=state.assisted?'Guided practice · Help used':'Guided practice · No hints used'
    actions.append(result,note)
    const picture=document.createElement('section')
    picture.className='picture'
    for(const key of ['tp','fp']){
      const legend=document.createElement('div')
      legend.textContent=names[key]+' · '+state.counts[key]
      const tray=document.createElement('div')
      tray.className='dots '+key
      tray.setAttribute('aria-hidden','true')
      for(let i=0;i<state.counts[key];i++)tray.append(document.createElement('i'))
      picture.append(legend,tray)
    }
    actions.append(picture)
    button(actions,'Change the fraud rate →',()=>send({type:'start_prior'}),'go')
    button(actions,'Try again',()=>send({type:'new'}),'secondary')
  }
  paint()
  if(announce&&sound)speak()
}
async function load(){
  const response=await fetch('/api/session',{cache:'no-store'})
  if(!response.ok)throw Error()
  render(await response.json(),false)
}
async function send(event){
  if(busy)return
  busy=true
  stop()
  $('error').textContent=''
  const request=pending||{event_id:crypto.randomUUID(),session_id:state.session_id,task_id:state.task_id,snapshot_id:state.snapshot_id,revision:state.revision,event}
  const controls=[...document.querySelectorAll('main button,main input')].filter(b=>b.id!=='repeat')
  controls.forEach(b=>b.disabled=true)
  try{
    const r=await fetch('/api/turns',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request),signal:AbortSignal.timeout(8000)})
    const data=await r.json()
    const retry=!!pending
    pending=null
    if(r.status===409||retry&&r.ok)await load()
    else if(r.ok)render(data)
    if(!r.ok)$('error').textContent=data.error||'Reload to resume the current session.'
    if(r.ok&&event.type==='set_prior'){
      document.querySelector('.choices [aria-pressed="true"]').focus({preventScroll:true})
    }else if(r.ok&&innerWidth<=820)$(state.phase==='construct'?'groups':'speech').scrollIntoView({block:'center'})
  }catch{
    pending=request
    $('error').textContent='No reply. Keep the server running. '
    button($('error'),'Retry same move',()=>send(event))
  }finally{
    busy=false
    if(!pending)controls.forEach(b=>b.disabled=false)
  }
}
load().catch(()=>{$('speech').textContent='Unable to connect. Start the local server and reload this page.'})
