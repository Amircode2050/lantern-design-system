/* Lantern UI behaviour: tabs, dialogs and tooltips. No dependencies; include once, anywhere on the page.
   Tabs: role="tablist" > role="tab" with aria-controls; arrow keys, Home and End move the selection (mirrored right to left).
   Dialogs: a button with data-open="<dialog id>" opens it; data-close inside closes it.
   Tooltips: Escape hides the one in view until the pointer or focus leaves it. */
(() => {
  const selectTab = (tab, focus) => {
    for (const t of tab.closest('[role="tablist"]').querySelectorAll('[role="tab"]')) {
      const on = t === tab;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      const panel = document.getElementById(t.getAttribute("aria-controls"));
      if (panel) panel.hidden = !on;
    }
    if (focus) tab.focus();
  };
  document.addEventListener("click", (e) => {
    const el = e.target.closest?.('[data-open], [data-close], [role="tab"]');
    if (!el) return;
    if (el.dataset.open !== undefined) document.getElementById(el.dataset.open)?.showModal();
    else if (el.dataset.close !== undefined) el.closest("dialog")?.close();
    else selectTab(el);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") for (const t of document.querySelectorAll(".tip:is(:hover, :focus-within)")) t.classList.add("tip-off");
    const tab = e.target.closest?.('[role="tab"]');
    if (!tab) return;
    const tabs = [...tab.closest('[role="tablist"]').querySelectorAll('[role="tab"]')], i = tabs.indexOf(tab), n = tabs.length;
    const fwd = getComputedStyle(tab).direction === "rtl" ? -1 : 1;
    const step = { ArrowRight: fwd, ArrowLeft: -fwd, Home: -i, End: n - 1 - i }[e.key];
    if (step === undefined) return;
    e.preventDefault();
    selectTab(tabs[(i + step + n) % n], true);
  });
  const reset = (e) => {
    const tip = e.target.closest?.(".tip");
    if (tip && !tip.contains(e.relatedTarget)) tip.classList.remove("tip-off");
  };
  document.addEventListener("mouseout", reset);
  document.addEventListener("focusout", reset);
})();
