/* Anonymous public demo. Only validated moves come back for storage. */
const hostedRequest=(()=>{
  const key='senku.guided.v1'
  const read=()=>localStorage.getItem(key)||'[]'
  const result=(data,status=200)=>new Response(JSON.stringify(data),{status})
  let current
  return async function(path,options={}){
    const raw=read()
    const body=options.body?JSON.parse(options.body):null
    if(body&&current!==raw)return result({error:'Your progress changed in another tab. Check the updated board.'},409)
    if(path==='/api/reset'){
      if(body?.confirm!=='delete-progress')return result({error:'Confirm reset.'},400)
      localStorage.removeItem(key)
      current='[]'
      return result({cleared:true})
    }
    const history=JSON.parse(raw)
    const reply=await fetch('/api/play',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({history,event:body?.event||null}),signal:options.signal})
    if(!reply.ok)return reply
    const data=await reply.json()
    if(read()!==raw)return result({error:'Another tab changed this lesson. Reload to continue.'},409)
    if(data.saved){
      history.push(data.saved)
      localStorage.setItem(key,JSON.stringify(history))
    }
    current=read()
    return result(data.view)
  }
})()
