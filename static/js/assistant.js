'use strict';

function setupAssistant(host, selection) {
  const presets = {
    'Ollama': ['ollama', 'http://127.0.0.1:11434', 'qwen2.5-coder:1.5b'],
    'LM Studio': ['chat', 'http://127.0.0.1:1234/v1', ''],
    'OpenAI': ['responses', 'https://api.openai.com/v1', 'gpt-6-luna'],
    'Claude': ['claude', 'https://api.anthropic.com/v1', 'claude-sonnet-4-6'],
    'Gemini': ['gemini', 'https://generativelanguage.googleapis.com/v1beta', 'gemini-3.5-flash-lite'],
    'DeepSeek': ['chat', 'https://api.deepseek.com', 'deepseek-flash'],
    '通义千问': ['chat', 'https://dashscope.aliyuncs.com/compatible-mode/v1', 'qwen-plus'],
    '智谱 GLM': ['chat', 'https://open.bigmodel.cn/api/paas/v4', 'glm-4.5-flash'],
    'Kimi': ['chat', 'https://api.moonshot.cn/v1', 'kimi-k2.5'],
    '硅基流动': ['chat', 'https://api.siliconflow.cn/v1', ''],
    '自定义': ['chat', '', '']
  };
  const modal = $('ai'), setup = $('aiSetup'), query = $('aiQuery');
  const provider = $('provider'), format = $('format'), endpoint = $('endpoint'), model = $('model'), key = $('apiKey');
  const question = $('prompt'), preview = $('aiPreview'), schema = $('aiSchema');
  let serial = 0, pending, saved, table, answerTable;
  for (const name of Object.keys(presets)) provider.add(new Option(name, name));

  function notice(message = '', error = false) {
    $('aiStatus').hidden = !message;
    $('aiNotice').textContent = message;
    $('aiNotice').classList.toggle('error', error);
  }
  function busy(value) {
    setup.disabled = query.disabled = $('aiSettings').disabled = value;
    $('aiCancel').hidden = !value;
  }
  function request(action, message, args, done) {
    if (!host) return notice('请在 QuickLook 中打开数据库', true);
    if (pending) return;
    pending = {id: --serial, done};
    busy(true);
    notice(message);
    host.postMessage({id: pending.id, action: 'ai.' + action, ...args});
  }
  function cancelRequest() {
    if (pending) host.postMessage({action: 'ai.cancel', id: --serial});
    pending = null;
    busy(false);
    notice();
  }
  host?.addEventListener('message', ({data}) => {
    if (!data.ai || !pending || data.id !== pending.id) return;
    if (data.percent != null) {
      notice(data.percent === 100 ? '正在校验模型…' : '正在下载模型  ' + data.percent + '%');
      return;
    }
    const {done} = pending;
    pending = null;
    busy(false);
    notice();
    if (data.error) return notice(data.error, true);
    done(data.data);
  });

  function updateFields() {
    const local = format.value === 'ollama';
    $('offline').hidden = $('aiList').hidden = !local;
    $('keyWrap').hidden = local;
    key.value = '';
    key.placeholder = saved?.hasKey && saved.options?.endpoint === endpoint.value.trim().replace(/\/+$/, '') &&
      saved.options.format === format.value ? '已加密保存，留空沿用' : '使用 Windows 账户加密保存，本机服务可留空';
    $('modelList').replaceChildren();
    notice();
  }
  function chooseProvider() {
    [format.value, endpoint.value, model.value] = presets[provider.value];
    updateFields();
  }
  provider.onchange = chooseProvider;
  format.onchange = endpoint.oninput = updateFields;
  function showSettings() {
    $('aiTitle').textContent = '模型设置';
    query.hidden = $('aiSettings').hidden = true;
    setup.hidden = false;
    const opts = saved?.options;
    $('aiClear').hidden = $('aiBack').hidden = !opts;
    if (opts) {
      provider.value = opts.provider;
      format.value = opts.format;
      endpoint.value = opts.endpoint;
      model.value = opts.model;
      updateFields();
    } else {
      provider.selectedIndex = 0;
      chooseProvider();
    }
    provider.focus();
  }
  function resetAnswer(sql = '') {
    answerTable = table;
    preview.textContent = sql;
    preview.hidden = $('aiApply').hidden = !sql;
    $('aiGenerate').className = sql ? 'outlined' : 'primary';
    $('aiScope').textContent = sql ? '填入后手动运行' : (table != null && schema.checked ? '仅发送问题和表结构' : '仅发送问题');
    $('aiGenerate').disabled = !question.value.trim();
    notice();
    if (sql) sessions.changed();
  }
  function showQuery() {
    key.value = '';
    setup.hidden = true;
    query.hidden = $('aiSettings').hidden = false;
    $('aiTitle').textContent = 'AI 助手';
    $('aiTarget').textContent = saved.options.model + '  ·  ' + saved.options.endpoint;
    $('schemaChoice').hidden = table == null;
    $('aiTable').textContent = $('aiTable').title = '附带结构  ·  ' + table;
    resetAnswer(answerTable === table ? preview.textContent : '');
    question.focus();
  }
  $('assistant').onclick = () => {
    table = selection();
    setup.hidden = query.hidden = $('aiSettings').hidden = true;
    modal.showModal();
    request('config', '读取设置…', {}, data => {
      saved = data;
      if (saved.options) showQuery();
      else showSettings();
    });
  };
  $('aiSettings').onclick = showSettings;
  $('aiBack').onclick = showQuery;
  $('aiCancel').onclick = cancelRequest;
  $('aiClose').onclick = () => modal.close();
  modal.onclose = () => { cancelRequest(); key.value = ''; };
  const settings = () => ({
    options: {provider: provider.value, format: format.value, endpoint: endpoint.value.trim(), model: model.value.trim()},
    key: key.value
  });
  $('aiTest').onclick = () => request('test', '正在测试连接…', settings(), () => notice('连接成功'));
  $('aiSave').onclick = () => request('save', '保存中…', settings(), data => {
    saved = data;
    showQuery();
  });
  $('aiClear').onclick = () => {
    if ($('aiClear').textContent !== '确认清除') {
      $('aiClear').textContent = '确认清除';
      return;
    }
    request('clear', '清除中…', {}, data => { saved = data; showSettings(); notice('已清除模型设置和密钥'); });
  };
  $('aiClear').onblur = () => { $('aiClear').textContent = '清除设置'; };
  const offline = () => ({options: {...settings().options, model: presets.Ollama[2]}});
  $('aiList').onclick = () => request('models', '读取模型中…', offline(), models => {
    $('modelList').replaceChildren(...models.map(name => new Option(name, name)));
    if (!models.length) return notice('本机尚未安装模型');
    if (!models.includes(model.value)) model.value = models.find(name => !/embed/i.test(name)) || models[0];
    model.focus();
    model.select();
    notice('已读取 ' + models.length + ' 个模型，可在模型名称中选择');
  });
  $('aiPull').onclick = () => request('pull', '正在通过 Ollama 下载模型，请保持预览窗口打开…', offline(), name => {
    model.value = name;
    notice('模型已就绪，保存后即可使用');
  });
  question.oninput = schema.onchange = () => resetAnswer();
  $('aiGenerate').onclick = () => {
    resetAnswer();
    request('generate', '正在生成 SQL…', {
      prompt: question.value.trim(), name: schema.checked ? table : null, options: saved.options
    }, resetAnswer);
  };
  question.onkeydown = event => {
    if (event.ctrlKey && event.key === 'Enter' && !event.isComposing) {
      event.preventDefault();
      $('aiGenerate').click();
    }
  };
  $('aiApply').onclick = () => {
    const editor = $('sql');
    modal.close();
    editor.focus();
    editor.select();
    if (!document.execCommand('insertText', false, preview.textContent)) editor.value = preview.textContent;
    editor.dispatchEvent(new InputEvent('input', {bubbles: true, inputType: 'insertReplacementText'}));
    editor.setSelectionRange(0, 0);
    editor.scrollTop = 0;
  };
  return {
    snapshot() {
      return {question: question.value, schema: schema.checked, answer: preview.textContent, table: answerTable};
    },
    restore(draft) {
      question.value = draft?.question || '';
      schema.checked = draft?.schema !== false;
      answerTable = draft?.table;
      preview.textContent = draft?.answer || '';
    }
  };
}
