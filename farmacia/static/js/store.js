/* ==========================================================================
   Aduviri Farmacia · Interacciones de la tienda
   ========================================================================== */
(function () {
  "use strict";

  const onReady = (fn) => {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", fn, { once: true });
    } else {
      fn();
    }
  };

  /* ------------------------------------------------------------------------
     Toasts
     ------------------------------------------------------------------------ */
  function initToasts() {
    const stack = document.querySelector("[data-toast-stack]");
    if (!stack) return;

    const dismiss = (toast) => {
      if (!toast || toast.classList.contains("is-leaving")) return;
      toast.classList.add("is-leaving");
      window.setTimeout(() => toast.remove(), 260);
    };

    stack.querySelectorAll("[data-toast]").forEach((toast) => {
      const close = toast.querySelector("[data-toast-close]");
      if (close) close.addEventListener("click", () => dismiss(toast));
      window.setTimeout(() => dismiss(toast), 6200);
    });
  }

  /* ------------------------------------------------------------------------
     Menú móvil
     ------------------------------------------------------------------------ */
  function initMobileMenu() {
    const toggle = document.querySelector("[data-mobile-toggle]");
    const menu = document.querySelector("[data-mobile-menu]");
    if (!toggle || !menu) return;

    const setOpen = (open) => {
      menu.hidden = !open;
      toggle.setAttribute("aria-expanded", String(open));
      document.body.classList.toggle("no-scroll", open);
    };

    toggle.addEventListener("click", () => setOpen(menu.hidden));
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !menu.hidden) setOpen(false);
    });
    window.addEventListener("resize", () => {
      if (window.innerWidth > 1020 && !menu.hidden) setOpen(false);
    });
  }

  /* ------------------------------------------------------------------------
     Popover de cuenta
     ------------------------------------------------------------------------ */
  function initAccountPopover() {
    const pop = document.querySelector(".account-pop");
    if (!pop) return;

    document.addEventListener("click", (event) => {
      if (pop.open && !pop.contains(event.target)) pop.open = false;
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && pop.open) pop.open = false;
    });
  }

  /* ------------------------------------------------------------------------
     Selectores de cantidad
     ------------------------------------------------------------------------ */
  function initQtySteppers() {
    document.querySelectorAll("[data-qty]").forEach((stepper) => {
      const input = stepper.querySelector("[data-qty-input]");
      const minus = stepper.querySelector("[data-qty-minus]");
      const plus = stepper.querySelector("[data-qty-plus]");
      if (!input) return;

      const min = Number(input.getAttribute("min") || 1);
      const max = Number(input.getAttribute("max") || 99);

      const clamp = (value) => Math.min(Math.max(value, min), Math.max(max, min));

      if (minus) {
        minus.addEventListener("click", () => {
          input.value = String(clamp((Number(input.value) || min) - 1));
          input.dispatchEvent(new Event("change", { bubbles: true }));
        });
      }
      if (plus) {
        plus.addEventListener("click", () => {
          input.value = String(clamp((Number(input.value) || min) + 1));
          input.dispatchEvent(new Event("change", { bubbles: true }));
        });
      }
      input.addEventListener("blur", () => {
        input.value = String(clamp(Number(input.value) || min));
      });
    });
  }

  /* ------------------------------------------------------------------------
     Búsqueda con sugerencias
     ------------------------------------------------------------------------ */
  function initSearchSuggest() {
    const form = document.querySelector("[data-search-form]");
    if (!form) return;

    const input = form.querySelector("input[type='search']");
    const panel = form.querySelector("[data-search-suggest]");
    if (!input || !panel) return;

    let timer = null;
    let controller = null;

    const iconSvg =
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="8.5" width="17" height="7" rx="3.5" transform="rotate(-38 12 12)"></rect><path d="m9 15 6-6"></path></svg>';

    const escapeHtml = (value) =>
      String(value || "").replace(/[&<>"']/g, (char) => {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[char];
      });

    const price = (value) => {
      const amount = Number(value || 0);
      return "Bs. " + amount.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    };

    const hide = () => {
      panel.hidden = true;
      panel.innerHTML = "";
    };

    const render = (items) => {
      if (!items.length) {
        panel.innerHTML = '<div class="search-suggest__empty">Sin resultados para tu búsqueda.</div>';
        panel.hidden = false;
        return;
      }
      panel.innerHTML = items
        .map((item) => {
          return (
            '<a href="/producto/' +
            encodeURIComponent(item.slug) +
            '">' +
            '<span class="search-suggest__icon">' +
            iconSvg +
            "</span>" +
            '<span class="search-suggest__info">' +
            "<strong>" +
            escapeHtml(item.name) +
            "</strong>" +
            "<span>" +
            escapeHtml(item.category || "Producto") +
            (item.presentation ? " · " + escapeHtml(item.presentation) : "") +
            "</span>" +
            "</span>" +
            '<span class="search-suggest__price">' +
            price(item.price) +
            "</span>" +
            "</a>"
          );
        })
        .join("");
      panel.hidden = false;
    };

    const search = () => {
      const term = input.value.trim();
      if (term.length < 2) {
        hide();
        return;
      }
      if (controller) controller.abort();
      controller = new AbortController();

      fetch("/api/products?q=" + encodeURIComponent(term) + "&limit=6", {
        signal: controller.signal,
        headers: { Accept: "application/json" },
      })
        .then((response) => (response.ok ? response.json() : []))
        .then((items) => {
          if (Array.isArray(items)) render(items);
        })
        .catch((error) => {
          if (error.name !== "AbortError") hide();
        });
    };

    input.addEventListener("input", () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(search, 240);
    });

    input.addEventListener("focus", () => {
      if (input.value.trim().length >= 2) search();
    });

    document.addEventListener("click", (event) => {
      if (!form.contains(event.target)) hide();
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") hide();
    });

    form.addEventListener("submit", () => hide());
  }

  /* ------------------------------------------------------------------------
     Carrusel principal de la farmacia
     ------------------------------------------------------------------------ */
  function initCarousel() {
    const carousel = document.querySelector("[data-carousel]");
    if (!carousel) return;

    const slides = Array.from(carousel.querySelectorAll("[data-slide]"));
    const dots = Array.from(carousel.querySelectorAll("[data-carousel-dot]"));
    const prev = carousel.querySelector("[data-carousel-prev]");
    const next = carousel.querySelector("[data-carousel-next]");
    if (slides.length < 2) return;

    let index = slides.findIndex((slide) => slide.classList.contains("is-active"));
    if (index < 0) index = 0;
    let timer = null;
    const INTERVAL = 6500;

    const show = (target) => {
      index = (target + slides.length) % slides.length;
      slides.forEach((slide, position) => {
        const active = position === index;
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", active ? "false" : "true");
      });
      dots.forEach((dot, position) => {
        const active = position === index;
        dot.classList.toggle("is-active", active);
        dot.setAttribute("aria-selected", active ? "true" : "false");
      });
    };

    const start = () => {
      stop();
      timer = window.setInterval(() => show(index + 1), INTERVAL);
    };
    const stop = () => {
      if (timer) window.clearInterval(timer);
      timer = null;
    };
    const go = (target) => {
      show(target);
      start();
    };

    if (prev) prev.addEventListener("click", () => go(index - 1));
    if (next) next.addEventListener("click", () => go(index + 1));
    dots.forEach((dot, position) => dot.addEventListener("click", () => go(position)));

    carousel.addEventListener("mouseenter", stop);
    carousel.addEventListener("mouseleave", start);

    let touchStartX = null;
    carousel.addEventListener(
      "touchstart",
      (event) => {
        touchStartX = event.changedTouches[0].clientX;
      },
      { passive: true }
    );
    carousel.addEventListener(
      "touchend",
      (event) => {
        if (touchStartX === null) return;
        const delta = event.changedTouches[0].clientX - touchStartX;
        if (Math.abs(delta) > 45) go(index + (delta < 0 ? 1 : -1));
        touchStartX = null;
      },
      { passive: true }
    );

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) stop();
      else start();
    });

    start();
  }

  /* ------------------------------------------------------------------------
     Encabezado con sombra al desplazar
     ------------------------------------------------------------------------ */
  function initHeaderShadow() {
    const header = document.querySelector("[data-header]");
    if (!header) return;
    const update = () => {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    update();
    window.addEventListener("scroll", update, { passive: true });
  }

  onReady(() => {
    initToasts();
    initMobileMenu();
    initAccountPopover();
    initQtySteppers();
    initSearchSuggest();
    initCarousel();
    initHeaderShadow();
  });
})();
