document.addEventListener('DOMContentLoaded', function () {
  var prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- Mobile nav toggle ------------------------------------------------
  var navToggle = document.querySelector('.nav-toggle');
  var navLinks = document.querySelector('.nav-links');
  if (navToggle && navLinks) {
    var iconMenu = navToggle.querySelector('.icon-menu');
    var iconClose = navToggle.querySelector('.icon-close');
    var setIcons = function (isOpen) {
      if (iconMenu && iconClose) {
        iconMenu.hidden = isOpen;
        iconClose.hidden = !isOpen;
      }
    };
    navToggle.addEventListener('click', function () {
      var isOpen = navLinks.classList.toggle('open');
      navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      setIcons(isOpen);
    });
    navLinks.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        navLinks.classList.remove('open');
        navToggle.setAttribute('aria-expanded', 'false');
        setIcons(false);
      });
    });
  }

  // ---- Scroll reveal ------------------------------------------------------
  var revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !prefersReducedMotion) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.15 });
    revealEls.forEach(function (el) { observer.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // ---- Hero terminal "typing" signature -----------------------------------
  var output = document.getElementById('terminal-output');
  if (output) {
    var fullText = output.getAttribute('data-text') || '';
    if (prefersReducedMotion) {
      output.textContent = fullText;
    } else {
      var i = 0;
      output.textContent = '';
      var type = function () {
        if (i <= fullText.length) {
          output.textContent = fullText.slice(0, i);
          i++;
          setTimeout(type, 22);
        }
      };
      setTimeout(type, 500);
    }
  }
});
