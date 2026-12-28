const vm=require('vm'),fs=require('fs'),assert=require('assert');
const main={innerHTML:''}, fields={'#main':main,'#nav':{},'#heading':{},'#ask':{},'#close':{},'#chatForm':{},'#chips':{},'#range':null,'#region':null};
const ctx={document:{querySelector:k=>fields[k]||null},location:{hash:'#overview',protocol:'file:'},window:{},console,Date,Math};vm.createContext(ctx);vm.runInContext(fs.readFileSync('dist/results.js','utf8')+fs.readFileSync('dist/app.js','utf8'),ctx);
for(const page of ['overview','metro','forecast','bus','data']){ctx.location.hash='#'+page;vm.runInContext('render()',ctx);assert(main.innerHTML.includes('card'));assert(!main.innerHTML.includes('NaN'))}
for(const [q,answer] of [['What is 2027 forecast','12.35'],['Bus passengers now','34.88'],['Metro ridership November 2026','102.53'],['Model accuracy','4.09'],['Adyar bus depot','196']]){ctx.q=q;assert(vm.runInContext('route(q)',ctx).includes(answer),q)}
console.log('Dashboard and no-key data chatbot checks passed.')
