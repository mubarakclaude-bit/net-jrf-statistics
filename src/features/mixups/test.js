module.exports = async function (t) {
  const { page, expect } = t;
  await t.open();
  const view = "#v-f-mixups", items = view + " .mxi";
  const want = await page.evaluate(() => mixups().filter(m => modById(m.moduleId)).length);
  expect("lists every mix-up of the subject (" + want + ")", want > 40 && (await page.locator(items).count()) === want);
  const parts = await page.evaluate(() => [...document.querySelectorAll("#v-f-mixups .mxi")].filter(d => ["The mix-up.", "What is true.", "Why it happens.", "Counterexample.", "The mathematics.", "Try one", "Show the answer"].some(k => !d.textContent.includes(k)) || !d.querySelector("[data-topic][data-scene]") || new Set([...d.querySelectorAll("[data-scene]")].map(b => b.textContent)).size !== d.querySelectorAll("[data-scene]").length).map(d => d.dataset.mixup));
  expect("each shows all its parts and a lesson", !parts.length, parts.join(" "));
  const raw = await page.evaluate(() => [...document.querySelectorAll("#v-f-mixups .mxi")].filter(d => { const c = d.cloneNode(true); c.querySelectorAll(".fb").forEach(x => x.remove()); return /undefined|NaN|\[\[|\^|\\frac/.test(c.textContent); }).map(d => d.dataset.mixup));
  expect("no formula is left as raw markup", !raw.length, raw.join(" "));
  expect("no filter while nothing is wrong", (await page.locator("#mixups-only").count()) === 0);

  // the counts come from the learner's own answers
  await page.evaluate(() => { const m = mixups().find(x => x.id === "type1-type2"); S.att[m.practice[0]] = { o: 0, n: 1, t: 1 }; S.att[m.practice[1]] = { o: 1, n: 1, t: 1 }; render(); });
  expect("counts the questions answered wrong", (await page.textContent('[data-mixup="type1-type2"] summary')).includes("1 of 2 tried is wrong"));
  await page.click("#mixups-only");
  expect("can show only those with a wrong answer", (await page.locator(items).count()) < want && (await page.locator('[data-mixup="type1-type2"]').count()) === 1);

  // practise: a drill of its bank questions, the ones not yet right first
  await page.click('[data-mixup="type1-type2"] > summary'); await page.waitForTimeout(100);
  await page.evaluate(() => render());
  expect("an opened entry stays open when the view is redrawn", await page.evaluate(() => document.querySelector('[data-mixup="type1-type2"]').open));
  await page.click('[data-mix="type1-type2"]');
  await page.waitForFunction(() => S.route === "bank" && S.drill, null, { timeout: 20000 });
  const d = await page.evaluate(() => { const m = mixups().find(x => x.id === "type1-type2"); return { n: S.drill.list.length, all: m.practice.length, last: S.drill.list[S.drill.list.length - 1].id === m.practice[1], ids: S.drill.list.every(q => m.practice.includes(q.id)) }; });
  expect("Practise opens all its bank questions, those already right last", d.n === d.all && d.last && d.ids, JSON.stringify(d));

  // after a wrong answer in a set, the card for that option; its practice set returns to the set
  await page.evaluate(() => { const q = S.bank.inference.find(x => x.id === "j26v-q39-06"); startDrill([q, S.bank.inference[0]]); });
  await page.evaluate(() => { S.drill.pick = "B"; S.drill.shown = true; render(); });
  expect("a wrong option brings up its mix-up", (await page.locator("#v-bank .mxc").count()) === 1 && (await page.textContent("#v-bank .mxc")).includes("The two errors, size and power"));
  await page.click('#v-bank [data-mix="type1-type2"]'); await page.waitForFunction(() => S.drill && S.drill.back);
  expect("practice leaves out the question just answered", await page.evaluate(() => !S.drill.list.some(q => q.id === "j26v-q39-06")));
  expect("the way out is named", (await page.textContent("#v-bank .hd [data-exit]")).includes("Back to your set"));
  await page.click("#v-bank .hd [data-exit]");
  expect("leaving the practice returns to the set where it was", await page.evaluate(() => S.drill && !S.drill.back && S.drill.list.length === 2 && S.drill.shown && S.drill.pick === "B"));
  await page.evaluate(() => { S.drill.pick = S.drill.list[0].answer; render(); });
  expect("a right answer brings up nothing", (await page.locator("#v-bank .mxc").count()) === 0);

  // the lesson button opens the lesson at the section named
  await page.evaluate(() => { S.drill.pick = "B"; render(); }); await page.click("#v-bank .mxc [data-scene]");
  await page.waitForFunction(() => S.route === "learn" && S.learn.i >= 0, null, { timeout: 20000 });
  expect("the lesson opens at the section", await page.evaluate(() => { const l = mixups().find(x => x.id === "type1-type2").lessons[0]; return S.learn.topicId === l.t && S.lessons[l.t].scenes[S.learn.i].id === l.s; }));
};
