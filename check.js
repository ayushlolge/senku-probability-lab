// Served only by the smoke test. A delayed image holds load until the async journey finishes.
(async () => {
  const waitFor = async predicate => {
    for (let i=0; i<150; i++){
      if (predicate()) return
      await new Promise(r=>setTimeout(r,25))
    }
    throw Error(document.getElementById('error').textContent || 'Timeout at '+document.getElementById('stage').textContent)
  }
  const click = selector => {
    const b=document.querySelector(selector)
    if (!b || b.disabled || !b.getClientRects().length) throw Error('Missing control '+selector)
    b.click()
  }
  try {
    for (const [stage,buttons] of [
      ['Keep',['#topic-detector']],
      ['Predict',['.go']],
      ['Construct',['#tp','#fp','#part','#fp','.go']],
      ['Confirm',['.go']],
      ['Compare',['.go']],
      ['Review',[]]
    ]) {
      await waitFor(()=>document.getElementById('stage').textContent.includes(stage))
      if(document.documentElement.scrollWidth>innerWidth) throw Error('Overflow at '+stage)
      buttons.forEach(click)
    }
    if(!document.querySelector('.solution').textContent.includes('1/3') ||
      document.querySelectorAll('.dots.fp i').length!==198) throw Error('Unexpected result')
    document.body.dataset.check='passed'
  } catch(e) {document.body.dataset.check=String(e)}
  finally {await fetch('/complete')}
})()
