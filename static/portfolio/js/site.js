// Progressive enhancement only: every feature below degrades gracefully without JS.
(() => {
  "use strict";

  const root = document.documentElement;
  const header = document.querySelector(".site-header");

  // Theme: stored choice > system preference. The inline bootstrap in <head>
  // applies a stored choice before first paint; this resolves the rest.
  const systemLight = window.matchMedia("(prefers-color-scheme: light)");
  const storedTheme = () => {
    try {
      return localStorage.getItem("theme");
    } catch {
      return null;
    }
  };
  const applyTheme = (theme) => {
    root.dataset.theme = theme;
  };
  systemLight.addEventListener("change", (event) => {
    if (!storedTheme()) applyTheme(event.matches ? "light" : "dark");
  });
  document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const next = root.dataset.theme === "light" ? "dark" : "light";
      applyTheme(next);
      try {
        localStorage.setItem("theme", next);
      } catch {
        /* storage unavailable: the choice lasts for this page only */
      }
    });
  });

  // Header border once the page scrolls.
  const onScroll = () => header?.classList.toggle("is-scrolled", window.scrollY > 8);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  // Mobile navigation.
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.getElementById("site-nav");
  if (toggle && nav) {
    const setOpen = (open) => {
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? toggle.dataset.labelClose : toggle.dataset.labelOpen);
      nav.classList.toggle("is-open", open);
    };
    toggle.addEventListener("click", () => setOpen(toggle.getAttribute("aria-expanded") !== "true"));
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && nav.classList.contains("is-open")) {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  // Highlight the section currently in view in the main navigation.
  const links = new Map();
  nav?.querySelectorAll('a[href*="#"]').forEach((link) => {
    const id = link.hash.slice(1);
    if (document.getElementById(id)) links.set(id, link);
  });
  if (links.size && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const link = links.get(entry.target.id);
          if (!link) return;
          if (entry.isIntersecting) {
            links.forEach((other) => other.removeAttribute("aria-current"));
            link.setAttribute("aria-current", "true");
          }
        });
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    links.forEach((_, id) => observer.observe(document.getElementById(id)));
  }

  // Contact form: client-side hints that mirror the server rules.
  const form = document.querySelector(".form");
  if (form) {
    form.addEventListener("submit", (event) => {
      let firstInvalid = null;
      form.querySelectorAll("input[required], textarea[required]").forEach((field) => {
        const invalid = !field.value.trim() || (field.type === "email" && !field.checkValidity());
        field.closest(".field")?.classList.toggle("field--error", invalid);
        field.setAttribute("aria-invalid", String(invalid));
        if (invalid && !firstInvalid) firstInvalid = field;
      });
      if (firstInvalid) {
        event.preventDefault();
        firstInvalid.focus();
        return;
      }
      const submit = form.querySelector('[type="submit"]');
      submit?.setAttribute("aria-disabled", "true");
    });
  }
  const lang = document.documentElement.lang.startsWith("pt") ? "pt" : "en";
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Local time in Luanda, so visitors abroad know when to expect a reply.
  const clock = document.querySelector("[data-clock]");
  if (clock && "Intl" in window) {
    const format = new Intl.DateTimeFormat(lang === "pt" ? "pt-PT" : "en-GB", {
      hour: "2-digit",
      minute: "2-digit",
      timeZone: "Africa/Luanda",
    });
    const tick = () => {
      const now = new Date();
      clock.textContent = format.format(now);
      clock.dateTime = now.toISOString();
    };
    tick();
    setInterval(tick, 30000);
  }

  // Project filters by status. Hidden without JS, where every project shows.
  const filters = document.querySelector("[data-filters]");
  if (filters) {
    const rows = [...document.querySelectorAll(".registry__row")];
    const announce = document.querySelector("[data-filter-status]");
    const buttons = [...filters.querySelectorAll("[data-filter]")];
    filters.hidden = false;
    filters.addEventListener("click", (event) => {
      const button = event.target.closest("[data-filter]");
      if (!button || button.getAttribute("aria-pressed") === "true") return;
      const value = button.dataset.filter;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
      let shown = 0;
      rows.forEach((row) => {
        const match = value === "all" || row.dataset.status === value;
        const wasHidden = row.hidden;
        row.hidden = !match;
        if (match) {
          shown += 1;
          if (!reducedMotion && wasHidden) {
            row.classList.remove("is-entering");
            void row.offsetWidth; // restart the animation
            row.classList.add("is-entering");
          }
        }
      });
      if (announce) {
        announce.textContent =
          lang === "pt"
            ? `${shown} ${shown === 1 ? "projecto" : "projectos"}`
            : `${shown} ${shown === 1 ? "project" : "projects"}`;
      }
    });
  }

  // Copy email with confirmation.
  const copyButton = document.querySelector("[data-copy]");
  if (copyButton && navigator.clipboard) {
    const status = document.querySelector("[data-copy-status]");
    copyButton.hidden = false;
    let timer;
    copyButton.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(copyButton.dataset.copy);
        copyButton.classList.add("is-copied");
        if (status) status.textContent = copyButton.dataset.labelCopied;
        clearTimeout(timer);
        timer = setTimeout(() => {
          copyButton.classList.remove("is-copied");
          if (status) status.textContent = "";
        }, 2000);
      } catch {
        window.location.href = `mailto:${copyButton.dataset.copy}`;
      }
    });
  }

  // Character counter for the message field.
  document.querySelectorAll("[data-counter-for]").forEach((hint) => {
    const field = document.getElementById(hint.dataset.counterFor);
    const count = hint.querySelector("[data-count]");
    if (!field || !count) return;
    const max = Number(field.getAttribute("maxlength")) || 5000;
    const update = () => {
      count.textContent = field.value.length;
      hint.classList.toggle("is-near-limit", field.value.length > max * 0.9);
    };
    hint.hidden = false;
    field.addEventListener("input", update);
    update();
  });

  // Reading progress on case studies.
  const progress = document.querySelector("[data-progress]");
  if (progress) {
    let frame = 0;
    const measure = () => {
      frame = 0;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = max > 0 ? Math.min(window.scrollY / max, 1) : 0;
      progress.style.setProperty("--progress", ratio.toFixed(4));
    };
    window.addEventListener(
      "scroll",
      () => {
        if (!frame) frame = requestAnimationFrame(measure);
      },
      { passive: true },
    );
    measure();
  }
})();
