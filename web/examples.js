const topicNames={dice:'Dice',cards:'Cards',bags:'Two bags',detector:'Application'}
const lessonTitles={dice:'Two dice, one clue',cards:'Hearts and faces',bags:'Which bag was it?'}
const symbols={H:'♥',S:'♠',D:'♦',C:'♣'}
const suits={H:'hearts',S:'spades',D:'diamonds',C:'clubs'}
const colors={r:'Red',b:'Blue'}

function renderTopics(){
  resetTutor()
  renderProgress()
  const nav=$('topics')
  nav.replaceChildren()
  for(const [key,title] of Object.entries(topicNames)){
    const b=button(nav,title,()=>{if(key!==state.topic)send({type:'topic',value:key})})
    b.id='topic-'+key
    b.setAttribute('aria-current',key===state.topic?'page':'false')
  }
}

function startPractice(){
  const plan=state.progress.next
  $('progress').open=false
  if(plan.resume&&plan.topic===state.topic){
    const field=$('mixGuess')||actions.querySelector('input,button:not(:disabled)')
    field?.focus()
    return
  }
  send({type:'target_practice'})
}

function renderProgress(){
  const profile=state.progress
  $('progress').hidden=!profile
  if(!profile)return
  const skills=$('skills'), suggestion=$('suggestion')
  skills.replaceChildren()
  suggestion.replaceChildren()
  for(const row of profile.rows){
    const item=document.createElement('div')
    item.dataset.status=row.status
    const title=document.createElement('strong')
    title.textContent=row.title
    const label=document.createElement('span')
    label.textContent=row.label
    const note=document.createElement('div')
    note.textContent=row.topic?topicNames[row.topic]+' · '+row.rounds+(row.rounds===1?' round':' rounds'):''
    item.append(title,label,note)
    skills.append(item)
  }
  const plan=profile.next
  if(plan){
    const text=document.createElement('p')
    const title=document.createElement('strong')
    title.textContent=plan.title+' · '+plan.context
    text.append(title,document.createElement('br'),plan.reason)
    suggestion.append(text)
    button(suggestion,plan.resume?'Continue lesson':'Start practice',startPractice).id='nextPractice'
  }else suggestion.textContent='Finish a step to get a practice suggestion.'
}

document.getElementById('clearProfile').onclick=()=>{
  if(busy||pending)return
  stop()
  $('resetError').textContent=''
  $('confirmReset').showModal()
}
document.getElementById('cancelReset').onclick=()=>$('confirmReset').close()
document.getElementById('deleteProgress').onclick=async()=>{
  if(busy||pending)return
  busy=true
  $('deleteProgress').disabled=true
  $('cancelReset').disabled=true
  try{
    const body={session_id:state.session_id,revision:state.revision,confirm:'delete-progress'}
    const response=await lessonRequest('/api/reset',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify(body),signal:AbortSignal.timeout(8000)})
    if(!response.ok){
      $('resetError').textContent=(await response.json()).error||'Reload to check your progress.'
      return
    }
    $('confirmReset').close()
    $('progress').open=false
    await load()
  }catch{
    $('resetError').textContent='Could not confirm the reset. Reload to check your progress.'
    if(!$('confirmReset').open)$('error').textContent=$('resetError').textContent
  }finally{
    busy=false
    $('deleteProgress').disabled=$('cancelReset').disabled=false
  }
}

function drawDie(value,color){
  const die=document.createElement('span')
  die.className='die '+color
  const pips=['','5','19','159','1379','13579','134679'][value]
  for(const pos of pips){
    const pip=document.createElement('i')
    pip.style.gridArea=Math.ceil(+pos/3)+' / '+((+pos-1)%3+1)
    die.append(pip)
  }
  return die
}

function drawOutcome(el,id,topic){
  if(topic==='dice'){
    el.append(drawDie(id[0],'green'),drawDie(id[1],'gold'))
    el.setAttribute('aria-label','Green '+id[0]+', gold '+id[1]+', total '+(+id[0]+ +id[1]))
    el.title=el.getAttribute('aria-label')
  }else if(topic==='cards'){
    const rank=id.slice(1)
    el.classList.toggle('warm','HD'.includes(id[0]))
    el.innerHTML='<b>'+rank+'</b><span>'+symbols[id[0]]+'</span>'
    el.setAttribute('aria-label',({J:'Jack',Q:'Queen',K:'King',A:'Ace'}[rank]||rank)+' of '+suits[id[0]])
  }else{
    const n=state.weights[id]
    el.textContent='Bag '+id[0].toUpperCase()+' · '+colors[id[1]]
    const badge=document.createElement('strong')
    badge.textContent=n+' '+(n===1?'path':'paths')
    el.append(badge)
  }
}

function bagModel(board){
  const a=state.tickets
  const model=document.createElement('div')
  model.className='bagModel'
  for(const [name,n,red] of [['A',a,9],['B',10-a,1]]){
    const item=document.createElement('div')
    item.innerHTML='<strong>Bag '+name+'</strong><div class="marbles" aria-hidden="true"></div><div>'+red+' red · '+(10-red)+' blue</div><b>'+n+' of 10 tickets</b>'
    for(let i=0;i<10;i++){
      const ball=document.createElement('i')
      ball.className=i<red?'redBall':'blueBall'
      item.querySelector('.marbles').append(ball)
    }
    model.append(item)
  }
  board.append(model)
}

function probeTiles(ids, matches){
  const group=document.createElement('div')
  group.className='probeTiles sample '+state.topic
  const selected=new Set()
  for(const id of ids){
    const tile=button(group,'',()=>{
      if(selected.has(id))selected.delete(id)
      else selected.add(id)
      tile.setAttribute('aria-pressed',String(selected.has(id)))
    })
    drawOutcome(tile,id,state.topic)
    tile.id='check-'+id
    if(matches){
      tile.disabled=true
      const tag=document.createElement('span')
      tag.className='tag'
      tag.textContent=matches.includes(id)?'Fits':'Out'
      tile.setAttribute('aria-label',(tile.getAttribute('aria-label')||tile.textContent)+', '+tag.textContent)
      tile.classList.toggle('fits',matches.includes(id))
      tile.append(tag)
    }else tile.setAttribute('aria-pressed','false')
  }
  actions.append(group)
  return selected
}

function countEntry(label, id, submitLabel, kind){
  const l=document.createElement('label')
  l.textContent=label
  const field=document.createElement('input')
  field.id=id
  field.autocomplete='off'
  field.required=true
  field.maxLength=kind==='check'?3:128
  if(kind==='check')field.inputMode='numeric'
  else field.placeholder='Fraction, decimal or %'
  l.append(field)
  actions.append(l)
  button(actions,submitLabel,null,'checkButton').type='submit'
  actions.onsubmit=e=>{
    e.preventDefault()
    send({type:kind,value:field.value.trim()})
  }
}

function renderCheck(){
  const {mode,tiles}=state.check
  if(mode==='tiles'){
    const selection=probeTiles(tiles)
    button(actions,'Check this group',()=>send({type:'check',value:[...selection]}),'checkButton')
  }else countEntry('Count before simplifying','checkCount','Check my count','check')
  button(actions,'Go back and edit',()=>send({type:'edit'}),'restart')
}

function renderGuide(){
  const {mode,tiles,matches,sample,show_part}=state.guide
  if(mode==='tiles'){
    probeTiles(sample,matches)
    const back=button(actions,'Edit on the board',()=>{
      const tile=$('out-'+tiles[0])
      tile.focus({preventScroll:true})
      tile.scrollIntoView({block:'center'})
    },'restart')
    back.id='editBoard'
  }else{
    const bar=document.createElement('div')
    bar.className='countStrip'
    const detail=document.createElement('p')
    detail.className='guideText'
    const group=mode==='count'?state.pool:tiles
    const sizes=group.map(id=>state.weights[id])
    const total=sizes.reduce((a,b)=>a+b,0)
    for(const id of group){
      for(let i=0;i<state.weights[id];i++){
        const dot=document.createElement('i')
        if((show_part||mode==='mix')&&state.part.includes(id))dot.className='marked'
        bar.append(dot)
      }
    }
    bar.setAttribute('aria-hidden','true')
    if(mode==='mix')detail.textContent='Red paths · A '+sizes[0]+' (green) · B '+sizes[1]+' (gold)'
    else if(state.topic==='bags')detail.textContent=sizes.join(' + ')+' = '+total+' paths kept'
    else detail.textContent=total+' kept'
    if(mode==='count'&&show_part)detail.textContent+=' · Green dots are marked'
    actions.append(bar,detail)
  }
}

function renderExample(){
  const {topic,phase,ids,weights}=state
  const board=$('lab'), first=phase==='pool', pick=(first||phase==='part')&&!state.check
  const selected=new Set(first?state.pool:state.part)
  const eligible=first?ids:state.pool
  const title={pool:'01 / Keep',part:'02 / Mark',number:'03 / Calculate',done:'04 / Compare'}
  const description={
    dice:'Two fair dice roll independently. Each tile is one possible roll. Green comes first, gold second.',
    cards:'Draw one card uniformly from a shuffled 52-card deck. Jacks, queens and kings are face cards. Aces are not.',
    bags:'Pick one of ten tickets at random to choose a bag. Draw one ball at random from that bag. Each ticket can pair with ten balls.'
  }
  document.querySelector('h1').textContent=lessonTitles[topic]
  $('caption').textContent=topic==='bags'?'100 equally likely ticket–ball pairs':'Each outcome is equally likely before the clue.'
  $('detector').hidden=true
  $('help').hidden=true
  $('error').textContent=''
  $('speech').textContent=state.turn
  $('stage').textContent=title[phase]+(state.check?' · Quick check':'')
  if(state.practice)$('stage').textContent='Practice · '+$('stage').textContent
  actions.replaceChildren()
  actions.onsubmit=e=>e.preventDefault()
  board.hidden=false
  board.innerHTML='<h2></h2><p class="context"></p>'
  board.querySelector('h2').textContent='Given '+state.clue+', what’s the chance '+state.goal+'?'
  board.querySelector('.context').textContent=description[topic]
  if(topic==='bags')bagModel(board)
  const grid=document.createElement('div')
  grid.className='sample '+topic
  const tally=document.createElement('div')
  tally.className='tally'
  tally.setAttribute('aria-live','polite')
  const size=items=>[...items].reduce((n,i)=>n+weights[i],0)
  function paintSelection(){
    for(const id of ids){
      const el=$('out-'+id)
      el.setAttribute('aria-pressed',String(selected.has(id)))
      el.classList.toggle('outside',!eligible.includes(id))
      el.classList.toggle('inside',!first&&eligible.includes(id)&&!selected.has(id))
    }
    const unit=topic==='bags'?'paths':topic==='dice'?'rolls':'cards'
    tally.textContent=first?size(selected)+' of '+size(ids)+' '+unit+' selected':
      size(selected)+' marked · '+size(eligible)+' '+unit+' kept'
    $('error').textContent=''
  }
  function toggle(group){
    const active=group.filter(id=>eligible.includes(id))
    const remove=active.every(id=>selected.has(id))
    for(const id of active)remove?selected.delete(id):selected.add(id)
    paintSelection()
  }
  for(const id of ids){
    const el=button(grid,'',()=>isPaused()?inspectTile(id):toggle([id]),'outcome')
    el.id='out-'+id
    el.disabled=!pick||!eligible.includes(id)
    el.classList.toggle('trace',Boolean((state.check||state.guide)?.tiles.includes(id)))
    drawOutcome(el,id,topic)
  }
  board.append(grid,tally)
  if(first&&pick&&topic==='cards'){
    const shortcuts=document.createElement('div')
    shortcuts.className='shortcuts'
    shortcuts.append('Toggle a group ')
    for(const x of ['J','Q','K','H','S','D','C']){
      const b=button(shortcuts,symbols[x]||x,()=>toggle(ids.filter(i=>symbols[x]?i[0]===x:i.slice(1)===x)))
      b.setAttribute('aria-label','Toggle all '+(suits[x]||({J:'jacks',Q:'queens',K:'kings'}[x])))
    }
    board.append(shortcuts)
  }
  if(state.guide)renderGuide()
  if(state.check){
    renderCheck()
  }else if(pick){
    button(board,'Clear selection',()=>{selected.clear();paintSelection()},'restart')
    button(actions,first?'Keep these outcomes →':'Use my selection →',()=>{
      if(!selected.size){$('error').textContent='Select at least one outcome on the board.';return}
      send({type:'select',value:ids.filter(i=>selected.has(i))})
    },'go')
  }else if(phase==='number'){
    // Keep the submitted expression intact while the learner checks the denominator.
    entry('Your probability','fraction','Check my fraction →')
  }else{
    const answer=document.createElement('div')
    answer.className='solution'
    answer.textContent=state.result
    actions.append(answer)
    const note=document.createElement('p')
    note.className='note'
    if(state.guide?.mode==='mix'){
      note.textContent='Five tickets per bag · Prediction checked'
    }else{
      note.textContent=state.assisted?'Guided practice · Help used':'Completed without a hint this round'
    }
    actions.append(note)
    if(state.allowed.includes('tickets')){
      if(state.allowed.includes('predict_mix')){
        countEntry('What if each bag got 5 tickets? Predict the chance a red ball came from A.',
                   'mixGuess','Test my prediction','predict_mix')
      }
      const controls=document.createElement('div')
      controls.className='choices'
      for(const n of [1,3,5,9]){
        const b=button(controls,n+' / 10',()=>send({type:'tickets',value:n}))
        b.setAttribute('aria-pressed',String(state.tickets===n))
      }
      actions.append('Tickets for bag A',controls)
    }
    button(actions,'Reverse the question →',()=>send({type:'reverse'}),'go')
    const next=topic==='dice'?'cards':topic==='cards'?'bags':'dice'
    button(actions,'Explore '+topicNames[next],()=>send({type:'topic',value:next}),'secondary')
    button(actions,'Try this again',()=>send({type:'repeat_case'}),'restart')
    const plan=state.progress.next
    if(plan)button(actions,(plan.resume?'Continue':'Practise')+' · '+plan.title+' · '+plan.context,startPractice,'practiceLink')
  }
  if(phase!=='done')button(actions,'Show me how',()=>send({type:'show'}),'secondary')
  paintSelection()
  if(phase==='number'&&!state.check)$('value').value=state.previous_number
}
