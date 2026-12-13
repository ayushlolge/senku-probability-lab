const topicNames={dice:'Dice',cards:'Cards',bags:'Two bags',detector:'Application'}
const lessonTitles={dice:'Two dice, one clue',cards:'Hearts and faces',bags:'Which bag was it?'}
const symbols={H:'♥',S:'♠',D:'♦',C:'♣'}
const suits={H:'hearts',S:'spades',D:'diamonds',C:'clubs'}
const colors={r:'Red',b:'Blue'}

function renderTopics(){
  resetTutor()
  const nav=$('topics')
  nav.replaceChildren()
  for(const [key,title] of Object.entries(topicNames)){
    const b=button(nav,title,()=>{if(key!==state.topic)send({type:'topic',value:key})})
    b.id='topic-'+key
    b.setAttribute('aria-current',key===state.topic?'page':'false')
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

function renderExample(){
  const {topic,phase,ids,weights}=state
  const board=$('lab'), first=phase==='pool', pick=first||phase==='part'
  const selected=new Set(first?state.pool:state.part)
  const eligible=first?ids:state.pool
  const title={pool:'01 / Keep',part:'02 / Mark',number:'03 / Calculate',done:'04 / Compare'}
  const description={
    dice:'Two fair dice roll independently. Each tile is one possible roll. Green comes first, gold second.',
    cards:'Draw one card uniformly from a shuffled 52-card deck. Jacks, queens and kings are face cards. Aces are not.',
    bags:'Pick one of ten tickets at random to choose a bag. Draw one ball at random from that bag. Each ticket can pair with ten balls.'
  }
  document.querySelector('h1').textContent=lessonTitles[topic]
  $('stage').textContent=title[phase]
  $('caption').textContent=topic==='bags'?'100 equally likely ticket–ball pairs':'Each outcome is equally likely before the clue.'
  $('detector').hidden=true
  $('help').hidden=true
  $('error').textContent=''
  $('speech').textContent=state.turn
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
    drawOutcome(el,id,topic)
  }
  board.append(grid,tally)
  if(first&&topic==='cards'){
    const shortcuts=document.createElement('div')
    shortcuts.className='shortcuts'
    shortcuts.append('Toggle a group ')
    for(const x of ['J','Q','K','H','S','D','C']){
      const b=button(shortcuts,symbols[x]||x,()=>toggle(ids.filter(i=>symbols[x]?i[0]===x:i.slice(1)===x)))
      b.setAttribute('aria-label','Toggle all '+(suits[x]||({J:'jacks',Q:'queens',K:'kings'}[x])))
    }
    board.append(shortcuts)
  }
  if(pick){
    button(board,'Clear selection',()=>{selected.clear();paintSelection()},'restart')
    button(actions,first?'Keep these outcomes →':'Use my selection →',()=>{
      if(!selected.size){$('error').textContent='Select at least one outcome on the board.';return}
      send({type:'select',value:ids.filter(i=>selected.has(i))})
    },'go')
  }else if(phase==='number'){
    entry('Your probability','fraction','Check my fraction →')
  }else{
    const answer=document.createElement('div')
    answer.className='solution'
    answer.textContent=state.result
    actions.append(answer)
    const note=document.createElement('p')
    note.className='note'
    note.textContent=state.assisted?'Guided practice · Help used':'Completed without a hint this round'
    actions.append(note)
    if(state.allowed.includes('tickets')){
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
  }
  if(phase!=='done')button(actions,'Show me how',()=>send({type:'show'}),'secondary')
  paintSelection()
}
