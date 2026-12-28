/* On-device model. Explicit opt-in; no API key, no remote inference. */
(() => {
  const M='Llama-3.2-1B-Instruct-q4f32_1-MLC';
  const btn=document.querySelector('#enableLocalAI'), status=document.querySelector('#modelProgress'), badge=document.querySelector('#apiStatus');
  let engine=null,loading=false;
  const system='You explain transport analytics in the language of the question. Only use the supplied verified facts. Do not invent numbers, sources or data; never present forecasts as observations. If facts are insufficient, state that. Give a helpful, concise explanation. The exact computed answer is already displayed.';
  window.TransitLocalAI={get ready(){return !!engine;},async explain(question,facts,history){
    if(!engine)return '';
    const result=await engine.chat.completions.create({messages:[{role:'system',content:system},...history.map(x=>({role:x.role,content:x.content.slice(0,700)})),{role:'user',content:'Question: '+question+'\nVerified data: '+facts}],temperature:0.1,max_tokens:220,stream:false});
    return result.choices?.[0]?.message?.content?.trim()||'';
  }};
  btn.addEventListener('click',async()=>{
    if(loading||engine)return;
    if(!navigator.gpu){status.textContent='WebGPU is unavailable in this browser. Try current Chrome or Edge with hardware acceleration. Data assistant still works.';return;}
    loading=true;btn.disabled=true;status.textContent='Preparing local model… first download may take several minutes.';
    try{
      const gpu=await navigator.gpu.requestAdapter();
      if(!gpu)throw new Error('No compatible WebGPU adapter');
      const webllm=await import('https://esm.run/@mlc-ai/web-llm@0.2.84');
      engine=await webllm.CreateMLCEngine(M,{initProgressCallback:r=>{status.textContent='Loading local AI: '+Math.round((r.progress||0)*100)+'% · '+String(r.text||'').slice(0,150);}});
      status.textContent='Local language model ready. Inference takes place on this device.';badge.textContent='On-device AI · no API key';btn.textContent='Local AI ready';
    }catch(e){engine=null;status.textContent='Could not load local AI on this device. Data assistant still works. Check GPU and network, then retry.';btn.textContent='Retry local AI';btn.disabled=false;}
    finally{loading=false;}
  });
})();
