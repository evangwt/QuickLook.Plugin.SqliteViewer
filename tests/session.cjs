const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

module.exports = async function testSessions(browser, page, folder) {
  const file = '书店库存.sqlite';
  assert(fs.existsSync(path.join(folder,'portable.lock')));
  fs.mkdirSync(path.join(folder,'other'));
  fs.copyFileSync(path.join(folder,file),path.join(folder,'other',file),fs.constants.COPYFILE_EXCL);
  const errors = [];
  const $ = q=>page.locator(q);
  const click = q=>$(q).click();
  const press = key=>page.keyboard.press(key);
  const ready = ()=>page.waitForFunction(()=>!document.querySelector('#sessionButton').disabled &&
    (document.querySelector('#grid thead') || !document.querySelector('#sql').hidden));
  async function switchTo(target) {
    const old = page;
    fs.writeFileSync(path.join(folder,'switch'),target);
    for (let i=0;i<140;i++) {
      await new Promise(resolve=>setTimeout(resolve,75));
      const candidate = browser.contexts()[0].pages().find(p=>p!==old && !p.isClosed() && p.url()==='https://sqliteviewer.invalid/index.html');
      if (candidate) {page=candidate;break}
    }
    assert.notEqual(page,old,'test host did not switch files');
    page.on('pageerror',error=>errors.push(error.message));
    page.setDefaultTimeout(5000);
    await ready();
  }

  const sql = 'SELECT 书名 FROM books WHERE 库存 > 2 LIMIT 5; -- draft';
  await click('#sessionButton');
  assert(await $('#remember').isChecked());
  await click('#sessionClose');
  await click('[data-tab=query]');
  await $('#sql').fill(sql);
  await $('#sql').evaluate(e=>e.setSelectionRange(7,9));
  await switchTo('other');
  assert(await $('#sql').isHidden());
  await click('[data-tab=query]');
  await $('#sql').fill('SELECT 23');
  await switchTo('original');
  assert.equal(await $('#sql').inputValue(),sql);
  assert.deepEqual(await $('#sql').evaluate(e=>[e.selectionStart,e.selectionEnd]),[7,9]);
  assert.equal(await $('#grid tbody tr').count(),0);
  await $('#sql').press('Control+Enter');
  await page.waitForFunction(()=>document.querySelectorAll('tbody tr').length===5);
  await $('#sql').press('Control+r');
  await ready();
  assert.equal(await $('#sql').inputValue(),sql);
  assert.equal(await $('#grid tbody tr').count(),0);
  await click('[data-tab=page]');
  await ready();
  await $('#filter').fill('小王子');
  await press('Enter');
  await ready();
  await $('#size').selectOption('25');
  await ready();
  await click('#grid th:nth-child(2) button');
  await ready();
  await click('#next');
  await ready();
  await click('tbody tr:nth-child(5) td:nth-child(3)');
  const value = await $('td.selected').textContent();
  await switchTo('other');
  assert.equal(await $('#sql').inputValue(),'SELECT 23');
  await switchTo('original');
  assert.equal(await $('#filter').inputValue(),'小王子');
  assert.equal(await $('#size').inputValue(),'25');
  assert.equal(await $('#page').inputValue(),'2');
  assert.equal(await $('td.selected').textContent(),value);
  assert.equal(await $('#sql').inputValue(),sql);
  await click('#sessionButton');
  await click('#discard');
  await press('Escape');
  assert.equal(await $('#sql').inputValue(),sql);
  await click('#sessionButton');
  await click('#discard');
  await click('#sessionConfirm');
  await $('#sessionDialog').waitFor({state:'hidden'});
  await ready();
  assert.equal(await $('#page').inputValue(),'1');
  assert.equal(await $('#filter').inputValue(),'');
  assert.notEqual(await $('#sql').inputValue(),sql);
  await switchTo('other');
  assert.equal(await $('#sql').inputValue(),'SELECT 23');
  await click('#sessionButton');
  await click('#remember');
  await click('#sessionConfirm');
  await $('#sessionDialog').waitFor({state:'hidden'});
  assert.equal(await $('#sql').inputValue(),'SELECT 23');
  await switchTo('original');
  assert.notEqual(await $('#sql').inputValue(),sql);
  await switchTo('other');
  assert.notEqual(await $('#sql').inputValue(),'SELECT 23');
  await click('#sessionButton');
  assert(!await $('#remember').isChecked());
  assert.deepEqual(errors,[]);
  console.log('PASS file switch, path isolation, SQL draft, caret, table position, explicit discard and opt-out');
};
