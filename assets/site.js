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

  // Launch list: post to the list service when one is set, otherwise open a ready-to-send email.
  document.querySelectorAll("form.notify").forEach(form => {
    const note = form.querySelector(".form-note"), button = form.querySelector("button");
    form.addEventListener("submit", async ev => {
      ev.preventDefault();
      if (form.company.value) return;  // a bot filled the hidden field
      const email = form.email.value.trim(), endpoint = form.dataset.endpoint;
      form.classList.remove("error");
      if (!endpoint) {
        const subject = encodeURIComponent("Tell me when ImpacTAK launches");
        const body = encodeURIComponent(`Please email ${email} when ImpacTAK is on the App Store.`);
        location.href = `mailto:${form.dataset.mailto}?subject=${subject}&body=${body}`;
        form.classList.add("done");
        note.textContent = "Your mail app opened with the request. Send it and you're on the list.";
        return;
      }
      button.disabled = true;
      try {
        if (/\/\/app\.(kit|convertkit)\.com\/forms\//.test(endpoint)) {
          // Kit's form endpoint takes a plain form post; its reply can't be read cross-site, so a sent request counts.
          const data = new URLSearchParams({ email_address: email, "fields[source]": form.dataset.source });
          await fetch(endpoint, { method: "POST", mode: "no-cors", body: data });
        } else {
          const r = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" },
                                            body: JSON.stringify({ email, source: form.dataset.source }) });
          if (!r.ok) throw new Error(r.status);
        }
        form.classList.add("done");
        note.textContent = "You're on the list. We'll email you the day ImpacTAK is out.";
      } catch (e) {
        form.classList.add("error");
        note.textContent = "That didn't go through. Try again, or email " + form.dataset.mailto + ".";
      } finally { button.disabled = false; }
    });
  });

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

// Count App Store button clicks per page in GoatCounter (cookieless). Event path: app-store/<page>, title: where on the page.
document.addEventListener("click", e => {
  const a = e.target.closest && e.target.closest('a[href*="apps.apple.com"]');
  if (!a || !window.goatcounter || !window.goatcounter.count) return;
  const spot = a.closest("header") ? "menu" : a.closest("footer") ? "footer" : a.closest("#notify, .band") ? "bottom band" : "page";
  window.goatcounter.count({ path: "app-store" + location.pathname, title: "App Store click · " + spot, event: true });
});
