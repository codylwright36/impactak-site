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

  document.querySelectorAll(".walk").forEach(walk => {
    const steps = [...walk.querySelectorAll("li")], screens = [...walk.querySelectorAll(".stage img")];
    if (!steps.length) return;
    const show = i => {
      steps.forEach((s, j) => s.classList.toggle("active", j === i));
      screens.forEach((img, j) => { img.classList.toggle("on", j === i); img.classList.toggle("off", j !== i); });
    };
    show(0);
    const seen = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) show(steps.indexOf(e.target)); });
    }, { rootMargin: "-45% 0px -45% 0px" });
    steps.forEach(s => seen.observe(s));
    const fill = () => steps.forEach(s => {
      const r = s.getBoundingClientRect(), mid = innerHeight / 2;
      const p = Math.max(0, Math.min(1, (mid - r.top) / r.height));
      s.style.setProperty("--p", (p * 100).toFixed(1) + "%");
    });
    addEventListener("scroll", fill, { passive: true }); fill();
  });
});
