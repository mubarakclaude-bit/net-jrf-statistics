// Click-driven walk: no gotoScene() calls, no evaluate() shortcuts. For every authored
// topic, click the real tree row, click the real start button, then click Continue all
// the way to the quiz. This is the test that was missing: every earlier topic test drove
// the stepper programmatically, so a dead button could not have been caught.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium/chrome-linux/chrome' }).catch(() => chromium.launch());
  const p = await b.newPage({ viewport: { width: 1400, height: 1000 } });
  const errs = []; p.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/ERR_TUNNEL|fonts\.g/.test(m.text())) errs.push('CONSOLE ' + m.text()); });
  await p.goto('file://' + require('path').join(__dirname, '.cache', 'harness.html')); await p.waitForTimeout(1500);
  if (await p.locator('[data-login="me"]').count()) { await p.click('[data-login="me"]'); await p.waitForTimeout(800); }
  await p.click('[data-tab="learn"]'); await p.waitForTimeout(400);

  await p.waitForFunction(() => !!(S.lessonIdx && S.lessonIdx.topics), null, { timeout: 15000 });
  let topics = await p.evaluate(() => Object.keys(S.lessonIdx.topics).sort());
  // CLICKTEST_SHARD="i/n" (1-based) runs every n-th lesson, so CI can run n copies at once. Unset runs all of them.
  const shard = /^(\d+)\/(\d+)$/.exec(process.env.CLICKTEST_SHARD || '');
  if (shard) { const i = +shard[1] - 1, n = +shard[2]; topics = topics.filter((_, k) => k % n === i); console.log('shard ' + shard[1] + '/' + n + ': ' + topics.length + ' lessons'); }
  // CLICKTEST_TOPICS="a,b" runs only those topic ids (CI passes the lessons a pull request changed); an unknown id fails.
  // CLICKTEST_LIMIT=n runs only the first n (a smoke run when no lesson changed).
  const only = (process.env.CLICKTEST_TOPICS || '').split(',').filter(Boolean);
  if (only.length) {
    const missing = only.filter(t => !topics.includes(t));
    if (missing.length) { console.log('   FAIL unknown topic id(s): ' + missing.join(', ')); await b.close(); process.exit(1); }
    topics = topics.filter(t => only.includes(t)); console.log('only ' + topics.length + ' changed lesson(s): ' + topics.join(', '));
  }
  if (+process.env.CLICKTEST_LIMIT > 0) { topics = topics.slice(0, +process.env.CLICKTEST_LIMIT); console.log('smoke run: first ' + topics.length + ' lesson(s)'); }
  let fails = 0; const bad = m => { fails++; console.log('   FAIL ' + m); };
  // the app rebuilds its lesson list when it starts; the past-question counts and the anchors must survive that
  await p.waitForFunction(() => !!S.index, null, { timeout: 60000 }).catch(() => {});
  const kept = await p.evaluate(() => { const t = S.lessonIdx.topics['probability-t1'] || {}; return !!(t.exams && t.anchors && t.anchors.length); });
  if (!kept) bad('the lesson list lost its past-question counts or anchors at start');
  // a bar or a hat is drawn over its letter: that needs .ovr to be the box the mark is placed in
  const marks = await p.evaluate(() => { const d = document.createElement('p'); d.innerHTML = richText('x\u0304 and \u03b8\u0302'); document.body.appendChild(d);
    const e = [...d.querySelectorAll('.ovr')], ok = e.length === 2 && e.every(x => getComputedStyle(x).position === 'relative' && getComputedStyle(x).display === 'inline'); d.remove(); return ok; });
  if (!marks) bad('the bar over x or the hat over θ is not placed over its letter');

  for (const tid of topics) {
    // the tree shows one subject at a time: leave the last lesson (reading hides the header) and choose the subject there
    const subject = await p.evaluate(t => (S.fullCatalog.modules.find(m => m.id === S.lessonIdx.topics[t].moduleId) || {}).subject || '', tid);
    if (subject && await p.locator('#subjSel').count() && await p.inputValue('#subjSel') !== subject) { await p.evaluate(() => { resetLearn(null); render(); }); await p.waitForTimeout(150); await p.selectOption('#subjSel', subject); await p.waitForTimeout(300); }
    // open every module so the row is clickable, then click the row itself
    // leave any open lesson and show the path tree, so the row is on screen
    await p.evaluate(() => { S.navOpen = true; S.catalog.modules.forEach(m => S.open[m.id] = true);
      resetLearn(null); render(); });
    await p.waitForTimeout(250);
    const row = p.locator('[data-topic="' + tid + '"]');
    if (!await row.count()) { bad(tid + ': no row in the tree'); continue; }
    await row.first().click();
    // wait for the overview to settle, however long the fetch takes
    await p.waitForFunction(t => !!(S.lessons[t] && S.lessons[t].scenes), tid, { timeout: 15000 })
      .catch(() => {});
    await p.waitForTimeout(400);

    // the page lists every section once, and what it calls the mastery test is the mastery test
    const listed = await p.evaluate(t => { const L = S.lessons[t], at = q => [...document.querySelectorAll('.ovw ' + q)].map(x => +x.dataset.sc);
      const rows = at('.scrow [data-sc]'), quiz = at('.ovroute li:last-child [data-sc]').concat(at('.scrow:last-child [data-sc]').slice(-1));
      return rows.length === L.scenes.length && new Set(rows).size === rows.length && quiz.every(k => L.scenes[k].kind === 'quiz'); }, tid);
    if (!listed) bad(tid + ': the overview does not list every section once, or its test button opens something else');
    const start = p.locator('.startblk .sbmain button');
    if (!await start.count()) { bad(tid + ': no start button on the overview'); continue; }
    const label = ((await start.first().textContent()) || '').trim();
    const before = await p.evaluate(() => S.learn.i);
    await start.first().click();
    await p.waitForTimeout(700);
    const after = await p.evaluate(() => S.learn.i);
    if (after === before) { bad(tid + ': "' + label + '" did not move off ' + before); continue; }

    // now click Continue/Next in the footer until the quiz, counting the hops
    let hops = 0, stuck = null;
    for (let k = 0; k < 20; k++) {
      const kind = await p.evaluate(() => { const L = S.lessons[S.learn.topicId];
        return S.learn.i >= 0 && L ? L.scenes[S.learn.i].kind : null; });
      if (kind === 'quiz') break;
      const nx = p.locator('.scnav button.p').filter({ hasText: /Next|Continue|Finish/ });
      if (!await nx.count()) { stuck = 'no footer Next at scene ' + (await p.evaluate(() => S.learn.i) + 1) + ' (' + kind + ')'; break; }
      const i0 = await p.evaluate(() => S.learn.i);
      await nx.first().click(); await p.waitForTimeout(450);
      const i1 = await p.evaluate(() => S.learn.i);
      if (i1 === i0) { stuck = 'Next did not advance from scene ' + (i0 + 1) + ' (' + kind + ')'; break; }
      hops++;
    }
    const end = await p.evaluate(() => { const L = S.lessons[S.learn.topicId];
      return { i: S.learn.i, kind: L.scenes[S.learn.i].kind, n: L.scenes.length,
               seen: ((S.topics[S.learn.topicId] || {}).seen || []).length }; });
    if (stuck) bad(tid + ': ' + stuck);
    console.log('  ' + tid.padEnd(13) + ' "' + label.slice(0, 22).padEnd(22) + '" → ' + hops +
      ' clicks → scene ' + (end.i + 1) + '/' + end.n + ' (' + end.kind + ')  seen=' + end.seen +
      (stuck ? '   <-- STUCK' : ''));
    if (end.seen === 0) bad(tid + ': nothing recorded as seen after clicking through');
  }
  // an idea a lesson assumes opens where it is taught, and the way back restores the page that was left
  await p.evaluate(() => { resetLearn(null); render(); openTopic('maths-t14'); });
  await p.waitForSelector('[data-ovf="pre"] summary', { timeout: 15000 });
  await p.click('[data-ovf="pre"] summary');
  const goal = await p.evaluate(() => { const e = document.querySelector('[data-ovf="pre"] [data-prereq]'); return e && { t: e.dataset.prereq, s: e.dataset.scene }; });
  if (!goal) bad('maths-t14: no link under Before you start');
  else {
    await p.click('[data-ovf="pre"] [data-prereq]');
    const there = await p.waitForFunction(g => S.learn.topicId === g.t && S.lessons[g.t] && S.learn.i >= 0 && S.lessons[g.t].scenes[S.learn.i].id === g.s && !!document.querySelector('[data-lback]'), goal, { timeout: 15000 }).then(() => 1, () => 0);
    if (!there) bad('the link to ' + goal.t + ':' + goal.s + ' did not open that section with a way back');
    else { await p.click('[data-lback]'); await p.waitForTimeout(300);
      if (!await p.evaluate(() => S.learn.topicId === 'maths-t14' && S.learn.i < 0 && !document.querySelector('[data-lback]') && !!document.querySelector('[data-ovf="pre"][open] [data-prereq]'))) bad('going back did not restore the page that was left'); }
  }
  console.log('\nerrors: ' + (errs.join(' | ') || 'none'));
  console.log(fails ? 'FAILURES: ' + fails : 'every authored lesson starts and advances by clicking');
  await b.close(); process.exit(fails || errs.length ? 1 : 0);
})();
