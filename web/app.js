const $ = id => document.getElementById(id)
const lessonRequest = typeof hostedRequest === 'function' ? hostedRequest : fetch
const names = {tp:'Detected fraud', fp:'False alert', fn:'Missed fraud', tn:'Legitimate · no alert'}
const phases = {predict:'01  /  Predict', construct:'02  /  Construct', calculate:'03  /  Calculate', clarify:'03  /  Confirm', contrast:'04  /  Compare', review:'Review',predict_prior:'05  /  New population',explore:'06  /  Explore'}
let state, draft, role='pool', busy=false, sound=false, pending=null
const actions=$('actions')
const challengeStages={tune:'07  /  Design',justify:'08  /  Explain',boundary:'09  /  The limit',practice:'10  /  Field notes',reflection:'11  /  Reflection'}
const speakable='speechSynthesis' in window
let utterance
function stop(){ utterance=null; if(speakable) speechSynthesis.cancel(); $('stop').hidden=true }
function speak(){
  stop()
  if(!speakable||!state)return
  const paused=state.allowed.includes('ask')&&isPaused()
  if(paused)endDictation()
  const message=new SpeechSynthesisUtterance(paused?$('answer').textContent:state.turn+' '+state.result)
  utterance=message
  message.lang='en-IN'
  message.onend=message.onerror=()=>{if(utterance===message)$('stop').hidden=true}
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
  button(actions,'Tune the detector →',()=>send({type:'mission'}),'go')
  button(actions,'Try again',()=>send({type:'new'}),'secondary')
}
function render(next,announce=true){
  stop()
  const previous=state
  state=next
  const p=state.phase
  if(state.topic){
    renderTopics()
    if(state.topic!=='detector'){
      renderExample()
      if(announce&&sound)speak()
      return
    }
    document.querySelector('h1').textContent='The detector paradox'
    $('caption').textContent='Modelled counts · Routes are schematic'
  }
  $('lab').hidden=!challengeStages[p]
  $('detector').hidden=!!challengeStages[p]
  $('lab').replaceChildren()
  if(challengeStages[p]){
    renderChallenge(p)
    if(announce&&sound)speak()
    return
  }
  if(previous&&challengeStages[previous.phase])document.querySelector('h1').textContent='The detector paradox'
  draft={part:[...(state.rule.part||[])],pool:[...(state.rule.pool||[])]}
  role='pool'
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
    button(actions,'Jump to the 75% challenge',()=>send({type:'mission'}),'secondary')
    button(actions,'Try again',()=>send({type:'new'}),'secondary')
  }
  paint()
  if(announce&&sound)speak()
}
async function load(){
  const response=await lessonRequest('/api/session',{cache:'no-store'})
  if(!response.ok)throw Error()
  render(await response.json(),false)
}
let frozenControls
async function send(event){
  if(busy)return
  busy=true
  stop()
  $('error').textContent=''
  const request=pending||{event_id:crypto.randomUUID(),session_id:state.session_id,task_id:state.task_id,snapshot_id:state.snapshot_id,revision:state.revision,event}
  if(!pending)frozenControls=[...document.querySelectorAll('main button,main input')].filter(b=>b.id!=='repeat'&&!b.disabled)
  frozenControls.forEach(b=>b.disabled=true)
  try{
    const r=await lessonRequest('/api/turns',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request),signal:AbortSignal.timeout(15000)})
    const data=await r.json()
    const retry=!!pending
    pending=null
    if(r.ok&&request.event.type==='ask'&&retry){
      const latest=await lessonRequest('/api/session',{cache:'no-store'})
      if(!latest.ok)throw Error()
      const current=await latest.json()
      if((lessonRequest===fetch&&current.session_id!==data.session_id)||current.revision!==data.revision){
        render(current,false)
        return
      }
    }
    if(r.ok&&request.event.type==='ask'){
      state=data
      showReply(data.reply)
      return
    }
    if(r.status===409||retry&&r.ok)await load()
    else if(r.ok){
      render(data)
      if(event.type==='solve_case'&&state.phase==='practice'){
        $('count-part').value=event.part
        $('count-pool').value=event.pool
      }
    }
    if(!r.ok)$('error').textContent=data.error||'Reload to resume the current session.'
    if(r.ok&&event.type==='set_prior'){
      document.querySelector('.choices [aria-pressed="true"]').focus({preventScroll:true})
    }else if(r.ok&&state.topic&&state.topic!=='detector'){
      if(state.check||state.guide||event.type==='edit'){
        $('speech').tabIndex=-1
        $('speech').focus({preventScroll:true})
        $('speech').scrollIntoView({block:'nearest'})
      }else if(event.type==='topic'||event.type==='target_practice')$('topics').scrollIntoView({block:'nearest'})
      else if(innerWidth<=820)$(state.phase==='number'?'speech':'lab').scrollIntoView({block:'start'})
    }else if(r.ok&&innerWidth<=820)$(challengeStages[state.phase]?'lab':state.phase==='construct'?'groups':'speech').scrollIntoView({block:'start'})
  }catch{
    pending=request
    $('error').textContent=lessonRequest===fetch?'No reply. Keep the server running. ':'No reply. Check your connection and browser storage. '
    button($('error'),'Retry same move',()=>send(event))
  }finally{
    busy=false
    if(!pending)frozenControls.forEach(b=>b.disabled=false)
  }
}
load().catch(()=>{$('speech').textContent=lessonRequest===fetch?'Unable to connect. Start the local server and reload this page.':'Could not load this lesson. Check your connection and browser storage, then reload.'})

function renderChallenge(p){
  const board=$('lab'), camera=!!state.case
  document.querySelector('h1').textContent=camera?'The ranger’s inbox':'The 75% challenge'
  $('stage').textContent=challengeStages[p]
  $('speech').textContent=state.turn
  $('error').textContent=''
  $('help').hidden=true
  actions.replaceChildren()
  actions.onsubmit=e=>e.preventDefault()
  if(p==='tune'){
    board.innerHTML=`
      <div class="row"><h2>Alert pool</h2><small>Target ≥ 75%</small></div>
      <div class="meter"><strong id="share"></strong><span>real alerts</span><output id="verdict"></output></div>
      <div class="alert-key"><span>● 99 real</span><span id="falseCount"></span></div>
      <div id="poolDots" aria-hidden="true"></div>
      <div class="foot">One mark per alert · Faint spaces are empty</div>
      <label class="control" for="dial">False alerts <output id="number" for="dial"></output></label>
      <input type="range" id="dial" min="0" max="100" step="1" aria-describedby="rateInfo">
      <div class="limits"><span>0</span><span>Steps of 3</span><span>300</span></div>
      <p class="note" id="rateInfo"></p>`
    const dial=$('dial')
    dial.value=state.position
    const marks=Array.from({length:399},(_,i)=>{
      const mark=document.createElement('i')
      if(i<99)mark.className='real'
      $('poolDots').append(mark)
      return mark
    })
    function draw(){
      const n=Number(dial.value)*3
      marks.forEach((m,i)=>{if(i>=99)m.classList.toggle('false',i<99+n)})
      $('share').textContent=(9900/(99+n)).toFixed(1)+'%'
      $('verdict').textContent=99*4>=3*(99+n)?'On target':'Below target'
      $('falseCount').textContent='■ '+n+' false'
      $('number').textContent=n
      $('rateInfo').textContent='False alarm rate ≈ '+(n/99).toFixed(3)+'% of 9,900 legitimate payments. Fraud detection stays at 99%.'
      dial.setAttribute('aria-valuetext',n+' false alerts, '+$('share').textContent+' real')
    }
    dial.oninput=draw
    draw()
    button(actions,'Test my limit →',()=>send({type:'submit_limit',value:Number(dial.value)}),'go')
    button(actions,'Skip to field practice',()=>send({type:'practice'}),'secondary')
  }else if(p==='justify'||p==='boundary'){
    const worked=p==='boundary'
    board.innerHTML=`
      <small>Equal shares</small><h2>How big is the whole pool?</h2>
      <div class="tiles"><span>Real</span><span>Real</span><span>Real</span><span>False</span></div>
      <div class="bracket">99 real alerts</div>
      <p class="note">Each block is one quarter of the alert pool.</p>`
    if(worked){
      board.querySelectorAll('.tiles span').forEach(tile=>tile.textContent+=' · 33')
      const line=document.createElement('p')
      line.textContent='At 33 false alerts the real share is 75%. At 34 it falls to 74.44%.'
      board.append(line)
    }else{
      countForm([['total','All alerts']], 'Check the whole pool →', values=>({type:'submit_total',value:values.total}))
    }
  }else{
    const c=state.case
    board.innerHTML=`
      <small>Field notes · Camera 04</small>
      <h2>One night on the forest trail</h2>
      <p>The camera sent an alert for <b>${c.caught}</b> frames with animals. It missed <b>${c.missed}</b> other frames with animals.</p>
      <p>Moving branches triggered <b>${c.false}</b> alerts on empty frames. The other <b>${c.quiet}</b> empty frames caused no alert.</p>`
    if(p==='practice'){
      countForm([['part','Cases of interest'],['pool','Total in your chosen group']], 'Check my fraction →',
        values=>({type:'solve_case',...values}))
    }
  }
  if(state.allowed.includes('show_step')){
    button(actions,'Show a worked example',()=>send({type:'show_step'}),'secondary')
  }else{
    const answer=document.createElement('div')
    answer.className='solution'
    answer.textContent=state.result
    const note=document.createElement('p')
    note.className='note'
    note.textContent=state.solved?(state.assisted?'Solved with a cue':'Solved without a hint on this task'):'Worked example'
    actions.append(answer,note)
    button(actions,camera?'Another camera case →':'Try a camera case →',()=>send({type:'practice'}),'go')
  }
  button(actions,'Restart lesson',()=>send({type:'new'}),'restart')
}

function countForm(fields,caption,payload){
  for(const [key,label] of fields){
    const wrap=document.createElement('label')
    wrap.className='countField'
    wrap.textContent=label
    const input=document.createElement('input')
    input.id='count-'+key
    input.inputMode='numeric'
    input.maxLength=6
    input.required=true
    input.autocomplete='off'
    wrap.append(input)
    actions.append(wrap)
  }
  button(actions,caption,null,'go').type='submit'
  actions.onsubmit=e=>{
    e.preventDefault()
    const values=Object.fromEntries(fields.map(([key])=>[key,$('count-'+key).value.trim()]))
    send(payload(values))
  }
}
