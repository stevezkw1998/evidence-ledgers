"use strict";
(() => {
  const get = (id) => document.getElementById(id);
  const nav = get("cases");
  const buttons = [...document.querySelectorAll("[data-choice]")];
  let current = 0;
  const textNode = (tag, content) => {
    const element = document.createElement(tag);
    element.textContent = content;
    return element;
  };
  const pretty = (s) => s.replace(/_/g, " ");
  const cap = (s) => s[0].toUpperCase() + s.slice(1);
  const caseButtons = auditCases.map((item, index) => {
    const b = textNode("button", item.title);
    b.type = "button";
    b.addEventListener("click", () => show(index, true));
    nav.append(b);
    return b;
  });
  function show(index, setHash = false, focus = false) {
    current = index;
    const c = auditCases[index];
    if (setHash) window.history.replaceState(null, "", "#" + c.id);
    get("case-tag").textContent = `0${index + 1} / 0${auditCases.length}  ·  ${c.tag}`;
    get("task").textContent = c.task;
    get("task").tabIndex = -1;
    get("narrative").textContent = "“" + c.narrative + "”";
    get("trace").replaceChildren();
    get("pointers").replaceChildren();
    get("reason").textContent = "";
    get("verdict").textContent = "";
    get("comparison").textContent = "";
    get("revealed").hidden = true;
    get("locked").hidden = false;
    caseButtons.forEach((b, i) => b.setAttribute("aria-current", String(i === index)));
    buttons.forEach((b) => { b.disabled = false; b.setAttribute("aria-pressed", "false"); });
    if (focus) get("task").focus();
  }
  function reveal(choice) {
    const c = auditCases[current];
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.choice === choice)));
    get("trace").replaceChildren(...c.steps.map((step) => {
      const li = document.createElement("li");
      if (c.evidence_steps.includes(step.id)) li.className = "decisive";
      li.append(textNode("code", step.id), textNode("span", `${step.entity} · ${pretty(step.field)} → ${step.value}`));
      return li;
    }));
    get("pointers").replaceChildren(...c.requirements.map((rule) => {
      const li = document.createElement("li");
      const pointing = c.ledger.find((entry) => entry.requirement_id === rule.id);
      li.append(textNode("code", pointing?.step_id ?? "—"), textNode("span", `${rule.entity} · ${pretty(rule.field)} must equal ${rule.expected}`));
      return li;
    }));
    get("result").dataset.verdict = c.expected_verdict;
    get("locked").hidden = true;
    get("revealed").hidden = false;
    get("verdict").textContent = "With the ledger: " + cap(c.expected_verdict);
    get("reason").textContent = c.reason;
    get("comparison").textContent = "Your first-pass verdict: " + cap(choice) + ".";
  }
  buttons.forEach((b) => b.addEventListener("click", () => reveal(b.dataset.choice)));
  get("next").addEventListener("click", () => show((current + 1) % auditCases.length, true, true));
  window.addEventListener("hashchange", () => {
    const target = auditCases.findIndex((item) => "#" + item.id === window.location.hash);
    if (target >= 0) show(target);
  });
  const initial = auditCases.findIndex((item) => "#" + item.id === window.location.hash);
  nav.hidden = false;
  show(Math.max(0, initial));
})();
