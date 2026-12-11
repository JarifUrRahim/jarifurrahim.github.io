/* Living field: authored local rules; no network, storage or personal data. */
(() => {
  'use strict';
  const mount = document.getElementById('fieldLabControls');
  if (!mount) return;
  const stages = ['question', 'signal', 'model', 'interface', 'feedback', 'impact'];
  const labels = ['Question', 'Signal', 'Model', 'Interface', 'Feedback', 'Impact'];
  const initial = { noise: 20, feedback: true, mode: 'explore', seed: 1, stage: 'question' };
  let state = { ...initial }, visited = new Set(['question']);
  function restore() {
    const match = location.hash.match(/^#field=(\d{1,6}),(\d{1,3}),([01]),(quiet|explore),(question|signal|model|interface|feedback|impact)$/);
    if (!match) return;
    const seed = Number(match[1]), noise = Number(match[2]);
    if (seed < 1 || seed > 999999 || noise > 100) return;
    state = { seed, noise, feedback: match[3] === '1', mode: match[4], stage: match[5] };
    visited = new Set([state.stage]);
  }
  restore();
  mount.innerHTML = `<div class="field-console"><div class="field-inputs">
    <p class="field-kicker">An authored experiment · no account · stays in your browser</p>
    <h3>Can the signal find a useful path?</h3>
    <p>A learner has a goal, but the next step is unclear. Change the conditions and inspect the route. These are illustrative rules, not a prediction about a real person.</p>
    <fieldset><legend>Choose your atmosphere</legend><div class="field-buttons"><button type="button" data-field-mode="explore">Explore</button><button type="button" data-field-mode="quiet">Quiet</button></div></fieldset>
    <label class="field-range" for="fieldNoise">Signal noise <output id="fieldNoiseValue" for="fieldNoise">20 / 100</output></label>
    <input id="fieldNoise" type="range" min="0" max="100" step="1" value="20" aria-describedby="fieldNoiseHint">
    <p id="fieldNoiseHint" class="field-small">Below 40: clear context. 40–69: missing context. 70–100: conflicting context.</p>
    <label class="field-check"><input id="fieldFeedback" type="checkbox" checked> Keep human feedback connected</label>
    <div class="field-buttons"><button id="fieldSend" type="button">Send a signal</button><button id="fieldRevise" type="button">Try a clearer signal</button><button id="fieldReset" type="button">Reset experiment</button></div>
    <p class="field-small">Quiet stops decorative flow, not your controls. You can revisit any stage; there is no timer or score.</p>
    </div><div class="field-output"><p class="field-kicker">Your changing field</p><div id="fieldDiagram" class="field-diagram" aria-hidden="true"></div>
    <div class="field-buttons" role="group" aria-label="Explore the signal stages">${stages.map((stage, i) => `<button type="button" data-field-stage="${stage}" aria-pressed="${stage === state.stage}">${labels[i]}</button>`).join('')}</div>
    <div id="fieldResult" role="status" aria-live="polite" aria-atomic="true"></div>
    <details class="field-rules"><summary>Inspect the rules</summary><p>Noise below 40 leads to a visible next step. With feedback connected, higher noise asks for clarification. Without feedback, noise of 40 or more leaves the route unresolved. Nothing here evaluates your ability or reads your emotions.</p></details>
    <div class="field-note"><h4>Your visual trace</h4><p id="fieldTrace"></p><div class="field-buttons"><button id="fieldDownload" type="button">Download trace · SVG</button><button id="fieldShare" type="button">Copy scene link</button></div><label class="field-small" for="fieldShareLink">Replay this scene</label><input id="fieldShareLink" type="text" readonly spellcheck="false"><p id="fieldCopyStatus" class="field-small" role="status"></p></div>
    </div></div>`;
  const noise = document.getElementById('fieldNoise');
  const feedback = document.getElementById('fieldFeedback');
  const result = document.getElementById('fieldResult');
  let firstRun = null, runs = 0;
  function outcome() {
    if (state.noise < 40) return { key: 'clear', title: 'A next step is visible.', text: 'The context is clear enough to offer a reversible next step.', color: '#b2e4d3' };
    if (state.feedback) return { key: 'clarify', title: 'Ask before choosing.', text: 'Human feedback opens a clarification loop. The path pauses instead of guessing.', color: '#dfcd92' };
    return { key: 'unresolved', title: 'The route remains unresolved.', text: 'The context needs clarification, but the feedback connection is closed. Restore it or reduce the noise.', color: '#dba998' };
  }
  function sceneLink() {
    return `${location.origin}${location.pathname}#field=${state.seed},${state.noise},${state.feedback ? 1 : 0},${state.mode},${state.stage}`;
  }
  function diagram(exported = false) {
    const o = outcome(), active = stages.indexOf(state.stage);
    const positions = stages.map((_, i) => { const a = i * Math.PI / 3 - Math.PI / 2; const spread = i === active ? 1.1 : .97; return [180 + Math.cos(a) * 112 * spread, 152 + Math.sin(a) * 99 * spread]; });
    let edges = '', dots = '';
    positions.forEach((p, i) => {
      const next = positions[(i + 1) % 6], disconnected = !state.feedback && i >= 4;
      edges += `<path d="M ${p[0]} ${p[1]} L ${next[0]} ${next[1]}" stroke="${disconnected ? '#61746b' : o.color}" stroke-width="${i === active ? 2.5 : 1.2}" ${disconnected ? 'stroke-dasharray="4 7"' : ''} opacity="${disconnected ? '.35' : '.7'}"/>`;
      const shift = ((state.seed * 17 + i * 13) % 31) / 31;
      dots += `<circle cx="${p[0] + (next[0] - p[0]) * shift}" cy="${p[1] + (next[1] - p[1]) * shift}" r="3" fill="${o.color}" opacity="${disconnected ? 0 : .8}"/>`;
      dots += `<circle cx="${p[0]}" cy="${p[1]}" r="${i === active ? 8 : 5}" fill="${o.color}"/><text x="${p[0]}" y="${p[1] + (i === 0 ? -15 : 21)}" text-anchor="middle" fill="#e8ece4" font-size="11">${labels[i]}</text>`;
    });
    [[0,3],[1,4],[2,5]].forEach(([a,b]) => { const p=positions[a],q=positions[b]; edges += `<path d="M ${p[0]} ${p[1]} L ${q[0]} ${q[1]}" stroke="#dfcd92" stroke-dasharray="3 7" opacity="${state.noise / 250}"/>`; });
    const h = exported ? 410 : 310;
    const note = exported ? `<text x="22" y="337" fill="#b2e4d3" font-size="13">${o.title}</text><text x="22" y="362" fill="#b5c4bc" font-size="11">Noise ${state.noise}/100 · Feedback ${state.feedback ? 'connected' : 'disconnected'} · ${labels[active]}</text><text x="22" y="388" fill="#b5c4bc" font-size="10">www.jarifurrahim.one · Illustrative local experiment · Scene ${state.seed}</text>` : '';
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 ${h}" width="720" height="${h * 2}" role="img" aria-label="Six-stage illustrative signal trace"><rect width="360" height="${h}" fill="#111b18"/><circle cx="180" cy="152" r="67" fill="none" stroke="${o.color}" opacity=".15"/>${edges}${dots}<text x="180" y="148" text-anchor="middle" fill="#e8ece4" font-size="13">Human ↔ system</text><text x="180" y="169" text-anchor="middle" fill="#a5b8ae" font-size="10">${o.key === 'clear' ? 'a reversible next step' : o.key === 'clarify' ? 'clarification open' : 'clarification needed'}</text>${note}</svg>`;
  }
  function publish() {
    window.livingFieldState = { ...state };
    window.dispatchEvent(new CustomEvent('livingfieldchange', { detail: { ...state } }));
    noise.value = String(state.noise); feedback.checked = state.feedback;
    document.getElementById('fieldNoiseValue').textContent = `${state.noise} / 100`;
    mount.querySelectorAll('[data-field-mode]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.fieldMode === state.mode)));
    mount.querySelectorAll('[data-field-stage]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.fieldStage === state.stage)));
    const o = outcome();
    result.replaceChildren();
    const heading = document.createElement('h4'); heading.textContent = o.title;
    const p = document.createElement('p'); p.textContent = o.text; result.append(heading, p);
    document.getElementById('fieldDiagram').innerHTML = diagram();
    document.getElementById('fieldTrace').textContent = `${visited.size} of 6 stages explored · ${labels[stages.indexOf(state.stage)]} · ${runs} signals sent${firstRun ? ` · First result: ${firstRun}` : ''}. Your choices remain on this page only.`;
    document.getElementById('fieldShareLink').value = sceneLink();
    document.getElementById('living-field').dataset.mode = state.mode;
  }
  noise.addEventListener('input', () => { state.noise = Number(noise.value); publish(); });
  feedback.addEventListener('change', () => { state.feedback = feedback.checked; publish(); });
  mount.querySelectorAll('[data-field-mode]').forEach(b => b.addEventListener('click', () => { state.mode = b.dataset.fieldMode; publish(); }));
  mount.querySelectorAll('[data-field-stage]').forEach(b => b.addEventListener('click', () => document.querySelector(`[data-node="${b.dataset.fieldStage}"]`)?.click()));
  document.getElementById('fieldSend').addEventListener('click', () => {
    runs++; firstRun ||= outcome().title; state.seed = state.seed % 999999 + 1; publish();
    window.dispatchEvent(new CustomEvent('livingfieldsend', { detail: { ...state } }));
  });
  document.getElementById('fieldRevise').addEventListener('click', () => { state.noise = Math.max(0, state.noise - 30); state.feedback = true; publish(); });
  document.getElementById('fieldReset').addEventListener('click', () => {
    state = { ...initial }; visited = new Set(['question']); runs = 0; firstRun = null;
    document.querySelector('[data-node="question"]')?.click(); publish();
    document.getElementById('fieldCopyStatus').textContent = '';
  });
  window.addEventListener('livingfieldstage', e => {
    if (!stages.includes(e.detail?.stage)) return;
    state.stage = e.detail.stage; visited.add(state.stage); publish();
  });
  document.getElementById('fieldDownload').addEventListener('click', () => {
    const url = URL.createObjectURL(new Blob([diagram(true)], { type: 'image/svg+xml;charset=utf-8' }));
    const a = document.createElement('a'); a.href = url; a.download = `living-field-${state.seed}.svg`; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  document.getElementById('fieldShare').addEventListener('click', async () => {
    const status = document.getElementById('fieldCopyStatus');
    try { await navigator.clipboard.writeText(sceneLink()); status.textContent = 'Scene link copied. It contains settings only, not your visit history.'; }
    catch { const input = document.getElementById('fieldShareLink'); input.focus(); input.select(); status.textContent = 'Select and copy the scene link above.'; }
  });
  const focus = document.getElementById('fieldFocus');
  focus?.addEventListener('click', () => {
    const hero = document.querySelector('.hero-inner');
    const on = hero.classList.toggle('field-focused');
    focus.setAttribute('aria-pressed', String(on)); focus.textContent = on ? 'Leave focus view' : 'Focus view';
    window.dispatchEvent(new Event('resize'));
  });
  window.addEventListener('keydown', e => {
    if (e.key === 'Escape' && document.querySelector('.hero-inner.field-focused')) focus?.click();
  });
  const requestedStage = state.stage;
  publish();
  if (requestedStage !== 'question') document.querySelector(`[data-node="${requestedStage}"]`)?.click();
  window.addEventListener('hashchange', () => { restore(); publish(); document.querySelector(`[data-node="${state.stage}"]`)?.click(); });
})();
