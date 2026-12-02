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

  /* ------------------------------------------------------------------------
     Vista previa de imágenes por URL
     ------------------------------------------------------------------------ */
  function initImagePreview() {
    const preview = document.querySelector("[data-image-preview]");
    if (!preview) return;
    const input = document.querySelector("[data-crud-form] input[name='image_url']");
    if (!input) return;

    const render = (url) => {
      const value = (url || "").trim();
      if (!value) {
        preview.classList.remove("has-image");
        preview.innerHTML =
          '<span><svg class="icon" viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3"></rect><circle cx="8.5" cy="9.5" r="1.6"></circle><path d="m21 15-5-5L5 20"></path></svg><small>Pega una URL de imagen</small></span>';
        return;
      }
      preview.classList.add("has-image");
      const img = preview.querySelector("img");
      if (img) {
        img.src = value;
      } else {
        preview.innerHTML = "";
        const next = document.createElement("img");
        next.alt = "Vista previa";
        next.loading = "lazy";
        next.src = value;
        preview.appendChild(next);
      }
    };

    input.addEventListener("input", () => render(input.value));
    input.addEventListener("change", () => render(input.value));

    const image = preview.querySelector("img");
    if (image) {
      image.addEventListener("error", () => {
        preview.classList.remove("has-image");
        preview.innerHTML = '<span class="image-preview__error">No se pudo cargar la imagen</span>';
      });
    }
  }

  /* ------------------------------------------------------------------------
     Editor de productos de un pedido
     ------------------------------------------------------------------------ */
  function formatMoney(amount) {
    const fixed = (Math.round(amount * 100) / 100).toFixed(2);
    const [whole, decimals] = fixed.split(".");
    const grouped = whole.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    return "Bs. " + grouped + "," + decimals;
  }

  function initOrderItems() {
    const form = document.querySelector("[data-order-form]");
    if (!form) return;
    const rows = form.querySelector("[data-order-rows]");
    const template = form.querySelector("[data-order-template]");
    const addBtn = form.querySelector("[data-order-add]");
    const subtotalEl = form.querySelector("[data-order-subtotal]");
    const deliveryEl = form.querySelector("[data-order-delivery]");
    const totalEl = form.querySelector("[data-order-total]");
    if (!rows || !template || !subtotalEl) return;

    const fee = parseFloat(form.dataset.fee || "0") || 0;
    const threshold = parseFloat(form.dataset.threshold || "0") || 0;

    const recalc = () => {
      let subtotal = 0;
      rows.querySelectorAll("[data-order-row]").forEach((row) => {
        const select = row.querySelector("[data-order-product]");
        const qty = row.querySelector("[data-order-qty]");
        const lineCell = row.querySelector("[data-line-total]");
        const option = select && select.selectedOptions[0];
        const price = option && option.dataset.price ? parseFloat(option.dataset.price) : 0;
        const quantity = qty ? Math.max(parseInt(qty.value, 10) || 0, 0) : 0;
        const line = price * quantity;
        subtotal += line;
        if (lineCell) lineCell.textContent = formatMoney(line);
      });

      const delivery = subtotal <= 0 ? 0 : subtotal >= threshold ? 0 : fee;
      subtotalEl.textContent = formatMoney(subtotal);
      if (deliveryEl) deliveryEl.textContent = delivery === 0 ? "Gratis" : formatMoney(delivery);
      if (totalEl) totalEl.textContent = formatMoney(subtotal + delivery);
    };

    const bindRow = (row) => {
      const select = row.querySelector("[data-order-product]");
      const qty = row.querySelector("[data-order-qty]");
      const remove = row.querySelector("[data-order-remove]");
      if (select) select.addEventListener("change", recalc);
      if (qty) {
        qty.addEventListener("input", recalc);
        qty.addEventListener("change", recalc);
      }
      if (remove) {
        remove.addEventListener("click", () => {
          if (rows.querySelectorAll("[data-order-row]").length > 1) {
            row.remove();
          } else {
            if (select) select.value = "";
            if (qty) qty.value = "1";
          }
          recalc();
        });
      }
    };

    if (addBtn) {
      addBtn.addEventListener("click", () => {
        const fragment = template.content.cloneNode(true);
        rows.appendChild(fragment);
        const row = rows.lastElementChild;
        bindRow(row);
        const select = row.querySelector("[data-order-product]");
        if (select) select.focus();
        recalc();
      });
    }

    rows.querySelectorAll("[data-order-row]").forEach(bindRow);
    recalc();
  }

  onReady(() => {
    initToasts();
    initSidebar();
    initConfirms();
    initAdjustPopovers();
    initSubmitGuard();
    initImagePreview();
    initOrderItems();
  });
})();
