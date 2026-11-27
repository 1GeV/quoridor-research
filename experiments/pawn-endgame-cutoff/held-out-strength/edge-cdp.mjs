const sleep = ms => new Promise(r => setTimeout(r, ms));
const timeout = async (read, ms, description) => {
  const stop = Date.now() + ms;
  let error;
  while (Date.now() < stop) {
    try { const result = await read(); if (result) return result; }
    catch (e) { error = e; }
    await sleep(35);
  }
  throw Error('Timed out: ' + description, { cause:error });
};
async function cdp(url) {
  const ws = new WebSocket(url);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once:true });
    ws.addEventListener('error', reject, { once:true });
  });
  let id = 0;
  const pending = new Map(), errors = [], networkErrors = [];
  ws.addEventListener('message', ({ data }) => {
    const msg = JSON.parse(data);
    if (msg.method === 'Runtime.exceptionThrown')
      errors.push(msg.params.exceptionDetails.exception?.description ?? msg.params.exceptionDetails.text);
    if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
      errors.push(msg.params.args.map(x => x.description ?? x.value).join(' '));
    if (msg.method === 'Network.loadingFailed' && !msg.params.canceled)
      networkErrors.push(msg.params.errorText);
    if (!pending.has(msg.id)) return;
    const { resolve, reject, timer } = pending.get(msg.id);
    pending.delete(msg.id);
    clearTimeout(timer);
    if (msg.error) reject(Error(JSON.stringify(msg.error)));
    else resolve(msg.result);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const key = ++id, timer = setTimeout(() => {
      pending.delete(key);
      reject(Error('CDP timeout ' + method));
    }, 15000);
    pending.set(key, { resolve, reject, timer });
    ws.send(JSON.stringify({ id:key, method, params }));
  });
  const run = async (fn, ...args) => {
    const reply = await send('Runtime.evaluate', {
      expression:'(' + fn + ')(...' + JSON.stringify(args) + ')',
      awaitPromise:true, returnByValue:true,
    });
    if (reply.exceptionDetails)
      throw Error(reply.exceptionDetails.exception?.description ?? reply.exceptionDetails.text);
    return reply.result.value;
  };
  return {ws,send,run,errors,networkErrors};
}

export { cdp, timeout };
