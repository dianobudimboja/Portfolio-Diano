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
})();
