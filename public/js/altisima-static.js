/**
 * Lightweight interaction fallbacks for the static Altísima mirror.
 * Astra + restored Elementor chunks handle the primary UI. This script only
 * fills gaps (toggles / mobile menu / swiper) when those handlers are absent,
 * and never throws into the console.
 */
(function () {
  'use strict';

  function onReady(fn) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', fn);
    } else {
      fn();
    }
  }

  function elementorReady() {
    return !!(window.elementorFrontend && window.elementorFrontend.elementsHandler);
  }

  function initToggles() {
    if (elementorReady()) return;

    document.querySelectorAll('.elementor-toggle-item, .elementor-accordion-item').forEach(function (item) {
      var title = item.querySelector('.elementor-tab-title');
      var content = item.querySelector('.elementor-tab-content');
      if (!title || !content || title.dataset.altisimaBound) return;
      title.dataset.altisimaBound = '1';

      if (!title.classList.contains('elementor-active')) {
        content.style.display = 'none';
      }

      title.addEventListener('click', function (e) {
        e.preventDefault();
        var open = !title.classList.contains('elementor-active');
        title.classList.toggle('elementor-active', open);
        title.setAttribute('aria-expanded', open ? 'true' : 'false');
        content.style.display = open ? '' : 'none';
      });
    });
  }

  function initMobileMenu() {
    // Astra's frontend.min.js owns the hamburger; only bind if it left aria stale.
    document.querySelectorAll('.menu-toggle, .main-header-menu-toggle').forEach(function (btn) {
      if (btn.dataset.altisimaBound) return;
      btn.dataset.altisimaBound = '1';
      btn.addEventListener('click', function () {
        // Mirror Astra's toggle classes without fighting its handler.
        setTimeout(function () {
          var expanded = btn.getAttribute('aria-expanded') === 'true';
          document.documentElement.classList.toggle('ast-hamburger-menu-active', expanded);
          document.body.classList.toggle('ast-main-header-nav-open', expanded);
        }, 0);
      });
    });
  }

  function initSwipers() {
    if (typeof window.Swiper === 'undefined') return;
    if (elementorReady()) return;

    document.querySelectorAll('.elementor-main-swiper, .swiper:not(.swiper-initialized)').forEach(function (el) {
      if (el.swiper || el.classList.contains('swiper-initialized')) return;
      var slides = el.querySelectorAll('.swiper-slide');
      if (!slides.length) return;
      try {
        // eslint-disable-next-line no-new
        new window.Swiper(el, {
          slidesPerView: 'auto',
          spaceBetween: 16,
          loop: slides.length > 2,
          navigation: {
            nextEl: el.parentElement && el.parentElement.querySelector('.elementor-swiper-button-next'),
            prevEl: el.parentElement && el.parentElement.querySelector('.elementor-swiper-button-prev'),
          },
        });
      } catch (_) {
        /* ignore */
      }
    });
  }

  // Swallow orphaned chunk-load rejections if any dynamic import still 404s.
  window.addEventListener('unhandledrejection', function (event) {
    var msg = String((event && event.reason && (event.reason.message || event.reason)) || '');
    if (/Loading chunk \d+ failed/i.test(msg) || /ChunkLoadError/i.test(msg)) {
      event.preventDefault();
    }
  });

  onReady(function () {
    // Give Elementor a moment to boot; then fill any gaps.
    setTimeout(function () {
      try { initToggles(); } catch (_) {}
      try { initMobileMenu(); } catch (_) {}
      try { initSwipers(); } catch (_) {}
    }, 1000);
  });
})();
