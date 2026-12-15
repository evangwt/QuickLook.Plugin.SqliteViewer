const assert = require('node:assert/strict');
const http = require('node:http');

module.exports = async function testAssistant(page) {
  // Call only from the isolated portable host. Do not replace a user's saved profile.
  const calls = [];
  const sampleKey = 'test-key-for-loopback-only';
  const service = http.createServer(async (req, res) => {
    let raw = '';
    for await (const chunk of req) raw += chunk;
    const body = JSON.parse(raw || '{}');
    calls.push({path: req.url, body, headers: req.headers});
    const text = '```sql\nSELECT 17 AS n;\n```';
    res.setHeader('Content-Type', 'application/json');
    const reply = obj => res.end(JSON.stringify(obj));
    switch (req.url) {
      case '/v1/chat/completions': return reply({choices:[{message:{content:text}}]});
      case '/v1/responses': return reply({output:[{type:'reasoning'}, {content:[{type:'output_text',text}]}]});
      case '/v1/messages': return reply({content:[{type:'thinking'}, {type:'text',text}]});
      case '/v1/models/unit:generateContent': return reply({candidates:[{content:{parts:[{thought:true,text:'skip'}, {text}]}}]});
      case '/api/chat': return reply({message:{content:text}});
      case '/slow/api/tags':
      case '/api/tags': return reply({models:[{name:'unit'}]});
      case '/api/pull':
        res.write('{"status":"pulling","total":800000000,"completed":200000000}\n');
        return setTimeout(()=>reply({status:'success'}),80);
      case '/slow/api/pull':
        res.write('{"status":"pulling","total":800000000,"completed":200000000}\n');
        return setTimeout(()=>reply({status:'success'}),1300);
      case '/bad/chat/completions': return reply({choices:[{message:{content:'DELETE FROM some_table'}}]});
      case '/slow/chat/completions': return setTimeout(()=>reply({choices:[{message:{content:text}}]}),600);
      case '/redirect/chat/completions': res.writeHead(302,{Location:'/v1/chat/completions'});return res.end();
      default: res.statusCode=401;return reply({error:sampleKey});
    }
  });
  await new Promise(resolve=>service.listen(0,'127.0.0.1',resolve));
  const base = 'http://127.0.0.1:'+service.address().port;
  let seq = -900;
  const send = async (action, fields={}) => page.evaluate(args=>new Promise((resolve,reject)=>{
    const host = window.chrome.webview;
    const timer = setTimeout(()=>{host.removeEventListener('message',receive);reject(Error(args.action+' timed out'))},5000);
    function receive({data}) {
      if (!data.ai || data.id!==args.id || data.percent!=null) return;
      clearTimeout(timer);
      host.removeEventListener('message',receive);
      resolve(data);
    }
    host.addEventListener('message',receive);
    host.postMessage(args);
  }),{action:'ai.'+action,id:seq--,...fields});
  let changed = false;
  try {
    const current = await send('config');
    assert.equal(current.data.options,null,'Requires a fresh portable test profile');
    const options={format:'chat',model:'unit',provider:'自定义',endpoint:base+'/v1'};
    for (const [format,path] of Object.entries({chat:'/v1/chat/completions',responses:'/v1/responses',
      claude:'/v1/messages',gemini:'/v1/models/unit:generateContent',ollama:'/api/chat'})) {
      const local = format==='ollama';
      const opts = {...options,format,endpoint:local?base:options.endpoint};
      const answer = await send('test',{options:opts,key:sampleKey});
      assert.equal(answer.data,'SELECT 17 AS n;',format+' '+answer.error);
      const {headers,body,path:actual} = calls.at(-1);
      assert.equal(actual,path);
      if (format!=='gemini') assert.equal(body.model,'unit',format);
      if (format==='claude') {
        assert.equal(headers['x-api-key'],sampleKey);
        assert.equal(headers['anthropic-version'],'2023-06-01');
        assert.equal(body.messages.length,1);
        assert(body.system);
      } else if (format==='gemini') {
        assert.equal(headers['x-goog-api-key'],sampleKey);
        assert.equal(body.contents[0].parts[0].text,'Return SELECT 1');
      } else assert.equal(headers.authorization,local?undefined:'Bearer '+sampleKey);
      if (format==='responses') assert.equal(body.store,false);
      if (format==='chat' || local) assert.equal(body.messages[1].content,'Return SELECT 1');
    }
    const ollama = {format:'ollama',model:'unit',endpoint:base};
    assert.deepEqual((await send('models',{options:ollama})).data,['unit']);
    assert.equal((await send('pull',{options:ollama})).data,'qwen2.5-coder:1.5b');
    assert.equal(calls.at(-1).body.model,'qwen2.5-coder:1.5b');
    assert.equal(calls.at(-1).body.stream,true);
    const count = calls.length;
    for (const endpoint of ['http://invalid.example','https://invalid.example/?key=x','https://x@invalid.example']) {
      assert((await send('test',{options:{...options,endpoint}})).error);
    }
    assert((await send('pull',{options:{...ollama,endpoint:'https://invalid.example'}})).error);
    assert.equal(calls.length,count);
    const saved = await send('save',{options,key:sampleKey});
    changed = true;
    assert(saved.data.hasKey);
    assert(!JSON.stringify(await send('config')).includes(sampleKey));
    const name = await page.locator('#title').textContent();
    const prompt = 'Count rows';
    assert.equal((await send('generate',{options,name,prompt})).data,'SELECT 17 AS n;');
    const last = calls.at(-1);
    assert.equal(last.headers.authorization,'Bearer '+sampleKey);
    const schema = JSON.parse(last.body.messages[1].content.split('\nQuestion:')[0].slice('SQLite schema: '.length));
    assert.equal(schema.table,name);
    assert.deepEqual(Object.keys(schema),['table','columns']);
    assert(schema.columns.length>0 && schema.columns.every(c=>Object.keys(c).join(',')==='name,type,pk'));
    assert.equal((await send('generate',{options,prompt})).data,'SELECT 17 AS n;');
    assert.equal(calls.at(-1).body.messages[1].content,prompt);
    const previous = calls.length;
    assert((await send('generate',{options:{...options,model:'other'},prompt})).error);
    assert.equal(previous,calls.length);
    for (const [suffix,pattern] of [['bad',/只读/],['redirect',/302/],['unknown',/认证/]]) {
      const result = await send('test',{options:{...options,endpoint:base+'/'+suffix}});
      assert.match(result.error,pattern);
      assert(!result.error.includes(sampleKey));
      assert.equal(calls.at(-1).headers.authorization,undefined);
    }
    const click = q=>page.locator(q).click();
    await click('#assistant');
    await page.locator('#prompt').fill('Count distinct authors');
    await click('#aiSchema');
    await click('#aiGenerate');
    await page.locator('#aiApply').waitFor();
    const sent = calls.length;
    await page.reload();
    await page.locator('#assistant').waitFor();
    assert.equal(await page.locator('#grid tbody tr').count(),0);
    await click('#assistant');
    await page.locator('#aiPreview').waitFor();
    assert.equal(await page.locator('#prompt').inputValue(),'Count distinct authors');
    assert.equal(await page.locator('#aiSchema').isChecked(),false);
    assert.equal(await page.locator('#aiPreview').textContent(),'SELECT 17 AS n;');
    assert.equal(calls.length,sent);
    await click('#aiSettings');
    assert.equal(await page.locator('#apiKey').inputValue(),'');
    await page.locator('#endpoint').fill(base+'/slow');
    await click('#aiTest');
    await click('#aiCancel');
    await page.waitForTimeout(800);
    assert.equal(await page.locator('#aiNotice').textContent(),'');
    await page.locator('#provider').selectOption('Ollama');
    await page.locator('#endpoint').fill(base+'/slow');
    await click('#aiPull');
    await page.waitForFunction(()=>document.querySelector('#aiNotice').textContent.includes('25%'));
    await click('#aiCancel');
    await click('#aiList');
    await page.waitForFunction(()=>document.querySelector('#aiNotice').textContent.includes('已读取'));
    await click('#aiClear');
    await click('#aiClear');
    await page.waitForFunction(()=>document.querySelector('#aiClear').hidden);
    await click('#aiClose');
    assert.equal((await send('config')).data.options,null);
    changed = false;
    console.log('PASS five API formats, local model operations, key scope, prompt privacy, unsafe output, errors and cancellation');
  } finally {
    if (changed) await send('clear');
    service.close();
    service.closeAllConnections();
  }
};
