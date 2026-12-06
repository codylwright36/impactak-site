// Mobile menu, and the walkthrough: as each step scrolls to the middle of the screen, the phone beside it shows that
// step's screen and the step's progress line fills.
document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle"), nav = document.querySelector(".nav");
  if (toggle && nav) toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", open);
  });
  const menu = document.querySelector(".nav .menu");
  if (menu) menu.querySelector("button").addEventListener("click", () => menu.classList.toggle("open"));

  // Clips outside the sticky stage (phones, small screens) play while they're on screen.
  const clips = new IntersectionObserver(entries => entries.forEach(e => {
    const v = e.target;
    if (e.isIntersecting) { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}); } else v.pause();
  }), { threshold: .4 });
  document.querySelectorAll("video[data-src]").forEach(v => { if (!v.closest(".stage")) clips.observe(v); });

  document.querySelectorAll(".walk").forEach(walk => {
    const steps = [...walk.querySelectorAll("li")], screens = [...walk.querySelector(".stage .phone")?.children || []];
    if (!steps.length) return;
    const show = i => {
      steps.forEach((s, j) => s.classList.toggle("active", j === i));
      screens.forEach((el, j) => {
        el.classList.toggle("on", j === i); el.classList.toggle("off", j !== i);
        if (el.tagName !== "VIDEO") return;
        if (j === i) { if (!el.src) el.src = el.dataset.src; el.currentTime = 0; el.play().catch(() => {}); } else el.pause();
      });
    };
    let current = -1;
    const update = () => {
      const mid = innerHeight / 2;
      let best = 0, bestDistance = Infinity;
      steps.forEach((s, j) => {
        const r = s.getBoundingClientRect();
        const d = Math.abs(r.top + r.height / 2 - mid);
        if (d < bestDistance) { bestDistance = d; best = j; }
        s.style.setProperty("--p", (Math.max(0, Math.min(1, (mid - r.top) / r.height)) * 100).toFixed(1) + "%");
      });
      if (best !== current) { current = best; show(best); }
    };
    addEventListener("scroll", update, { passive: true }); addEventListener("resize", update); update();
  });
});
