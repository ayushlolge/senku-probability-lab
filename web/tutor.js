/* An interruption keeps the original board, its selection closure and input alive. */
let returnTo, pointed, recognition, savedControls
const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition
function isPaused(){return !$('tutor').hidden}

function endDictation(){
  const active=recognition
  recognition=null
  if(active)active.abort()
  $('dictate').textContent='Dictate'
  $('micStatus').textContent=''
  $('question').readOnly=false
}
function dictate(){
  if(recognition){recognition.stop();return}
  stop()
  const input=$('question')
  const status=$('micStatus')
  try{
    const mic=recognition=new Recognition()
    mic.lang='en-IN'
    mic.continuous=false
    mic.interimResults=false
    mic.onresult=e=>{
      if(recognition!==mic)return
      input.value=(input.value+' '+e.results[0][0].transcript).trim().slice(0,240)
      status.textContent='Review before sending.'
    }
    mic.onerror=()=>{
      if(recognition===mic)status.textContent='Speech unavailable. Type your question.'
    }
    mic.onend=()=>{
      if(recognition!==mic)return
      recognition=null
      $('dictate').textContent='Dictate'
      input.readOnly=false
      input.focus()
      if(status.textContent==='Listening…')status.textContent='Try again or type.'
    }
    input.readOnly=true
    $('dictate').textContent='Stop listening'
    status.textContent='Listening…'
    mic.start()
  }catch{
    endDictation()
    status.textContent='Speech unavailable. Type your question.'
  }
}

function resetTutor(){
  endDictation()
  pointed=returnTo=savedControls=null
  $('ask').hidden=!state.allowed.includes('ask')
  $('tutor').hidden=true
  $('topics').inert=false
  $('progress').inert=false
  $('speech').hidden=actions.hidden=false
  $('question').value=''
  $('answer').textContent=''
  $('exampleTiles').replaceChildren()
  $('prompts').replaceChildren()
  $('lab').classList.remove('inspecting')
}
function askQuestion(text){
  if(!text.trim()||busy||pending)return
  endDictation()
  send({type:'ask',text:text.trim(),target:pointed})
}
function inspectTile(id){
  pointed=id
  askQuestion('Explain this outcome')
}
function prompts(reply={}){
  const row=$('prompts')
  row.replaceChildren()
  const special={dice:'Why does order matter?',cards:'Is an ace a face card?',bags:'How do paths work?'}
  const step={pool:'What does given mean?',part:'What do I mark?',number:'What goes on the bottom?',done:'What changes in reverse?'}
  const suggestion=reply.follow||special[state.topic]
  const next=reply.intent==='pool'?'What changes in reverse?':step[state.phase]
  for(const label of [suggestion,next]){
    button(row,label,()=>askQuestion(label))
  }
}
function pauseLesson(){
  if(busy||pending)return
  stop()
  $('error').textContent=''
  $('ask').hidden=$('speech').hidden=actions.hidden=true
  $('topics').inert=true
  $('progress').inert=true
  $('tutor').hidden=false
  $('voice').hidden=!Recognition
  $('lab').classList.add('inspecting')
  savedControls=[...$('lab').querySelectorAll('button')].map(el=>[el,el.disabled])
  for(const [el] of savedControls)el.disabled=!el.classList.contains('outcome')
  $('answer').textContent='Tap any outcome to talk about it, or ask me a question. Your selection will stay as it is.'
  prompts()
  $('question').focus()
  $('tutor').scrollIntoView({block:'nearest'})
}
function showReply(reply){
  prompts(reply)
  const answer=$('answer')
  answer.textContent=reply.message
  const mini=$('exampleTiles')
  mini.replaceChildren()
  for(const id of state.ids)$('out-'+id).classList.toggle('referenced',reply.focus.includes(id))
  // Repeat short comparisons beside the reply on narrow screens.
  if(reply.focus.length<=4){
    for(const id of reply.focus){
      const copy=$('out-'+id).cloneNode(true)
      copy.removeAttribute('id')
      copy.removeAttribute('aria-pressed')
      copy.tabIndex=-1
      copy.disabled=true
      mini.append(copy)
    }
  }
  mini.className='sample '+state.topic
  $('question').value=''
  answer.focus({preventScroll:true})
  answer.scrollIntoView({block:'nearest'})
  if(sound)speak()
}
function resumeLesson(){
  if(busy||pending||!isPaused())return
  stop()
  const last=returnTo
  for(const [el,disabled] of savedControls){
    el.disabled=disabled
    el.classList.remove('referenced')
  }
  resetTutor()
  $('error').textContent=''
  const fallback=$('value')||$('lab').querySelector('.outcome:not(:disabled)')||actions.querySelector('input,button:not(:disabled)')
  const destination=last?.isConnected&&!last.disabled?last:fallback
  destination.focus()
  destination.scrollIntoView({block:'nearest'})
  if(sound)speak()
}

document.addEventListener('focusin',e=>{
  if(!isPaused()&&e.target.matches('#lab button,#actions input,#actions button'))returnTo=e.target
})
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&isPaused())resumeLesson()
})
document.addEventListener('visibilitychange',()=>{if(document.hidden)endDictation()})
document.getElementById('ask').onclick=pauseLesson
document.getElementById('resume').onclick=resumeLesson
document.getElementById('dictate').onclick=dictate
document.getElementById('tutor').onsubmit=e=>{
  e.preventDefault()
  if(!recognition)askQuestion($('question').value)
}
