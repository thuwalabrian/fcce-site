(function () {
  "use strict";

  // ---------- Mobile navigation ----------
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");

  if (toggle && nav) {
    const setOpen = (open) => {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      if (open) {
        window.requestAnimationFrame(() => {
          if (!nav.classList.contains("is-open")) return;
          const firstLink = nav.querySelector("a");
          firstLink && firstLink.focus();
        });
      }
    };

    toggle.addEventListener("click", () => {
      setOpen(!nav.classList.contains("is-open"));
    });

    nav.addEventListener("click", (event) => {
      if (event.target instanceof HTMLAnchorElement) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && nav.classList.contains("is-open")) {
        setOpen(false);
        toggle.focus();
      }
    });

    document.addEventListener("click", (event) => {
      if (nav.classList.contains("is-open") && !nav.contains(event.target) && !toggle.contains(event.target)) {
        setOpen(false);
      }
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 760 && nav.classList.contains("is-open")) setOpen(false);
    });
  }

  // ---------- Scroll reveal ----------
  const revealItems = document.querySelectorAll(".reveal");

  if (revealItems.length) {
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if ("IntersectionObserver" in window && !reducedMotion) {
      document.documentElement.classList.add("motion-ready");
      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("is-visible");
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
      );

      revealItems.forEach((item) => observer.observe(item));
    } else {
      revealItems.forEach((item) => item.classList.add("is-visible"));
    }
  }

  // ---------- Project filtering ----------
  const filterBar = document.querySelector("[data-filter-bar]");
  const projectGrid = document.querySelector("[data-project-grid]");

  if (filterBar && projectGrid) {
    const buttons = filterBar.querySelectorAll("[data-filter]");
    const cards = projectGrid.querySelectorAll("[data-year]");
    const controls = document.querySelector("[data-project-controls]");
    const search = document.querySelector("[data-project-search]");
    const category = document.querySelector("[data-project-category]");
    const clearButton = document.querySelector("[data-clear-project-filters]");
    const emptyState = document.querySelector("[data-no-projects]");
    let activeYear = "all";

    const updateProjects = () => {
      const query = search ? search.value.trim().toLowerCase() : "";
      const selectedCategory = category ? category.value : "all";
      let visibleCount = 0;

      cards.forEach((card) => {
        const matchesYear = activeYear === "all" || card.getAttribute("data-year") === activeYear;
        const matchesCategory = selectedCategory === "all" || card.getAttribute("data-category") === selectedCategory;
        const matchesSearch = !query || card.textContent.toLowerCase().includes(query);
        const show = matchesYear && matchesCategory && matchesSearch;
        card.classList.toggle("is-hidden", !show);
        if (show) visibleCount += 1;
      });

      if (emptyState) emptyState.hidden = visibleCount > 0;
      if (clearButton) clearButton.hidden = activeYear === "all" && selectedCategory === "all" && !query;
      const count = document.querySelector("[data-project-count]");
      if (count) count.textContent = `${visibleCount} ${visibleCount === 1 ? "project" : "projects"}`;
    };

    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        activeYear = button.getAttribute("data-filter") || "all";
        buttons.forEach((item) => {
          const isActive = item === button;
          item.classList.toggle("is-active", isActive);
          item.setAttribute("aria-pressed", isActive ? "true" : "false");
        });
        updateProjects();
      });
    });

    if (search) search.addEventListener("input", updateProjects);
    if (category) category.addEventListener("change", updateProjects);
    if (clearButton) {
      clearButton.addEventListener("click", () => {
        activeYear = "all";
        if (search) search.value = "";
        if (category) category.value = "all";
        buttons.forEach((button) => {
          const isActive = button.getAttribute("data-filter") === "all";
          button.classList.toggle("is-active", isActive);
          button.setAttribute("aria-pressed", isActive ? "true" : "false");
        });
        updateProjects();
        if (search) search.focus();
      });
    }

    if (controls) controls.hidden = false;
    updateProjects();
  }

  // ---------- Contact form (progressive enhancement) ----------
  const form = document.querySelector("[data-contact-form]");

  if (form) {
    const status = form.querySelector("[data-form-status]");
    const stepStatus = form.querySelector("[data-form-step-status]");
    const steps = Array.from(form.querySelectorAll("[data-form-step]"));
    const backButton = form.querySelector("[data-form-back]");
    const nextButton = form.querySelector("[data-form-next]");
    const submitButton = form.querySelector("[data-form-submit]");
    let currentStep = 0;

    const setStatus = (message, isError) => {
      if (!status) return;
      status.textContent = message;
      status.classList.toggle("is-error", Boolean(isError));
    };

    const showStep = (index, moveFocus) => {
      currentStep = index;
      steps.forEach((step, stepIndex) => {
        step.hidden = stepIndex !== currentStep;
      });
      if (backButton) backButton.hidden = currentStep === 0;
      if (nextButton) nextButton.hidden = currentStep === steps.length - 1;
      if (submitButton) submitButton.hidden = currentStep !== steps.length - 1;
      if (stepStatus) stepStatus.textContent = `Step ${currentStep + 1} of ${steps.length}: ${steps[currentStep].querySelector("[data-step-title]").textContent.replace(/^\d+\.\s*/, "")}`;
      if (moveFocus) steps[currentStep].querySelector("[data-step-title]").focus();
    };

    const validateCurrentStep = () => {
      const fields = steps[currentStep].querySelectorAll("input, select, textarea");
      for (const field of fields) {
        if (!field.checkValidity()) {
          setStatus(field.validationMessage, true);
          field.reportValidity();
          field.focus();
          return false;
        }
      }
      setStatus("", false);
      return true;
    };

    if (steps.length) {
      if (stepStatus) stepStatus.hidden = false;
      showStep(0, false);

      if (nextButton) {
        nextButton.addEventListener("click", () => {
          if (validateCurrentStep()) showStep(Math.min(currentStep + 1, steps.length - 1), true);
        });
      }
      if (backButton) {
        backButton.addEventListener("click", () => showStep(Math.max(currentStep - 1, 0), true));
      }
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();

      if (steps.length && currentStep < steps.length - 1) {
        if (validateCurrentStep()) showStep(currentStep + 1, true);
        return;
      }
      if (steps.length && !validateCurrentStep()) return;

      const name = form.querySelector("#name");
      const email = form.querySelector("#email");
      const message = form.querySelector("#message");

      if (!name || !name.value.trim()) {
        setStatus("Please enter your full name.", true);
        name && name.focus();
        return;
      }

      const emailValue = email ? email.value.trim() : "";
      if (!emailValue || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailValue)) {
        setStatus("Please enter a valid email address.", true);
        email && email.focus();
        return;
      }

      if (!message || !message.value.trim()) {
        setStatus("Please tell us a little about your project.", true);
        message && message.focus();
        return;
      }

      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = "Sending...";
      }

      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: { "Accept": "application/json", "X-Requested-With": "fetch" }
        });
        const data = await response.json();

        if (!response.ok || !data.ok) {
          setStatus((data.errors && data.errors.join(" ")) || "We couldn’t send your request. Please try again.", true);
          return;
        }

        setStatus(data.message || "Thank you — your request has been received.", false);
        form.reset();
      } catch (error) {
        setStatus("We couldn’t send your request. Please try again or email info@fcceconsultingmw.com.", true);
      } finally {
        if (submitButton) {
          submitButton.disabled = false;
          submitButton.textContent = "Send request";
        }
      }
    });
  }
})();