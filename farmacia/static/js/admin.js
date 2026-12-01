/* ==========================================================================
   Aduviri Farmacia · Interacciones del panel administrativo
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
     Sidebar móvil
     ------------------------------------------------------------------------ */
  function initSidebar() {
    const shell = document.querySelector("[data-admin-shell]");
    if (!shell) return;

    const sidebar = shell.querySelector("[data-admin-sidebar]");
    const overlay = shell.querySelector("[data-admin-overlay]");
    const openBtn = shell.querySelector("[data-admin-toggle]");
    const closeBtn = shell.querySelector("[data-admin-close]");
    if (!sidebar || !overlay) return;

    const setOpen = (open) => {
      sidebar.classList.toggle("is-open", open);
      overlay.hidden = !open;
      document.body.classList.toggle("no-scroll", open);
    };

    if (openBtn) openBtn.addEventListener("click", () => setOpen(true));
    if (closeBtn) closeBtn.addEventListener("click", () => setOpen(false));
    overlay.addEventListener("click", () => setOpen(false));

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setOpen(false);
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 1024) setOpen(false);
    });
  }

  /* ------------------------------------------------------------------------
     Confirmaciones
     ------------------------------------------------------------------------ */
  function initConfirms() {
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
      form.addEventListener("submit", (event) => {
        const message = form.getAttribute("data-confirm");
        if (message && !window.confirm(message)) {
          event.preventDefault();
        }
      });
    });
  }

  /* ------------------------------------------------------------------------
     Popovers de ajuste de inventario
     ------------------------------------------------------------------------ */
  function initAdjustPopovers() {
    const popovers = Array.from(document.querySelectorAll("details.adjust"));
    if (!popovers.length) return;

    const position = (popover) => {
      const panel = popover.querySelector(".adjust__panel");
      const summary = popover.querySelector("summary");
      if (!panel || !summary) return;

      const rect = summary.getBoundingClientRect();
      const width = panel.offsetWidth;
      const height = panel.offsetHeight;

      let left = rect.right - width;
      if (left < 10) left = 10;

      let top = rect.bottom + 6;
      if (top + height > window.innerHeight - 10) {
        const above = rect.top - height - 6;
        top = above >= 10 ? above : Math.max(10, window.innerHeight - height - 10);
      }

      panel.style.position = "fixed";
      panel.style.top = top + "px";
      panel.style.left = left + "px";
      panel.style.right = "auto";
    };

    const reset = (popover) => {
      const panel = popover.querySelector(".adjust__panel");
      if (!panel) return;
      panel.style.position = "";
      panel.style.top = "";
      panel.style.left = "";
      panel.style.right = "";
    };

    popovers.forEach((popover) => {
      popover.addEventListener("toggle", () => {
        if (popover.open) {
          popovers.forEach((other) => {
            if (other !== popover) other.open = false;
          });
          position(popover);
        } else {
          reset(popover);
        }
      });
    });

    const reposition = () => {
      popovers.forEach((popover) => {
        if (popover.open) position(popover);
      });
    };
    window.addEventListener("scroll", reposition, true);
    window.addEventListener("resize", reposition);

    document.addEventListener("click", (event) => {
      popovers.forEach((popover) => {
        if (popover.open && !popover.contains(event.target)) popover.open = false;
      });
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        popovers.forEach((popover) => {
          popover.open = false;
        });
      }
    });
  }

  /* ------------------------------------------------------------------------
     Envío único de formularios
     ------------------------------------------------------------------------ */
  function initSubmitGuard() {
    document.querySelectorAll("form").forEach((form) => {
      form.addEventListener("submit", () => {
        if (form.matches("[data-confirm]")) return;
        const button = form.querySelector("button[type='submit']");
        if (button && !button.disabled) {
          window.setTimeout(() => {
            button.disabled = true;
            button.classList.add("is-loading");
          }, 30);
        }
      });
    });
  }

  onReady(() => {
    initToasts();
    initSidebar();
    initConfirms();
    initAdjustPopovers();
    initSubmitGuard();
  });
})();
