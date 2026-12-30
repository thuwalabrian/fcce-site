(function () {
  "use strict";

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------- Mobile navigation ----------
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");
  const backdrop = document.querySelector("[data-nav-backdrop]");

  if (toggle && nav) {
    const setPageInert = (open) => {
      document.querySelectorAll("main, .site-footer, .whatsapp-fab").forEach((el) => {
        if (open) el.setAttribute("inert", "");
        else el.removeAttribute("inert");
      });
    };

    const setOpen = (open) => {
      nav.classList.toggle("is-open", open);
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      if (backdrop) backdrop.hidden = !open;
      setPageInert(open);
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

    if (backdrop) {
      backdrop.addEventListener("click", () => setOpen(false));
    }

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
      if (event.key === "Tab" && nav.classList.contains("is-open")) {
        const focusable = [toggle, ...nav.querySelectorAll("a, button")];
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 980 && nav.classList.contains("is-open")) setOpen(false);
    });
  }

  // ---------- Header, reading progress ----------
  const header = document.querySelector("[data-header]");
  const progress = document.querySelector("[data-scroll-progress]");
  const hasDarkHero = document.querySelector(".hero, .page-hero");

  const onScroll = () => {
    const y = window.scrollY || document.documentElement.scrollTop;
    if (header) {
      header.classList.toggle("is-scrolled", y > 12);
      header.classList.toggle("is-overlay", Boolean(hasDarkHero));
    }
    if (progress) {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      const value = scrollable > 0 ? Math.min(100, Math.round((y / scrollable) * 100)) : 0;
      progress.style.width = value + "%";
      progress.setAttribute("aria-valuenow", String(value));
    }
  };

  if (header || progress) {
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  const countNodes = document.querySelectorAll("[data-count]");
  if (countNodes.length) {
    const setCharge = (node, amount) => {
      const bar = node.parentElement && node.parentElement.querySelector("[data-charge-bar]");
      if (bar) bar.style.width = amount + "%";
    };
    const runCount = (node) => {
      const raw = node.getAttribute("data-count") || "";
      const match = raw.match(/^(\d+)(.*)$/);
      if (!match || reducedMotion) {
        node.textContent = raw;
        setCharge(node, 100);
        return;
      }
      const target = Number(match[1]);
      const suffix = match[2];
      const start = performance.now();
      const duration = 1100;
      const tick = (now) => {
        const t = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        node.textContent = String(Math.round(target * eased)) + suffix;
        setCharge(node, Math.round(eased * 100));
        if (t < 1) window.requestAnimationFrame(tick);
      };
      window.requestAnimationFrame(tick);
    };

    if ("IntersectionObserver" in window && !reducedMotion) {
      const countObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          runCount(entry.target);
          countObserver.unobserve(entry.target);
        });
      }, { threshold: 0.5 });
      countNodes.forEach((node) => countObserver.observe(node));
    } else {
      countNodes.forEach((node) => runCount(node));
    }
  }

  const serviceButtons = document.querySelectorAll("[data-service-filter]");
  const serviceCards = document.querySelectorAll("[data-service-group]");
  if (serviceButtons.length && serviceCards.length) {
    const serviceEmpty = document.querySelector("[data-no-services]");
    const serviceCount = document.querySelector("[data-service-count]");
    const applyServiceFilter = (filter) => {
      let visible = 0;
      serviceCards.forEach((card) => {
        const show = filter === "all" || card.getAttribute("data-service-group") === filter;
        card.classList.toggle("is-hidden", !show);
        if (show) visible += 1;
      });
      serviceButtons.forEach((button) => {
        const active = button.getAttribute("data-service-filter") === filter;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", active ? "true" : "false");
      });
      if (serviceEmpty) serviceEmpty.hidden = visible > 0;
      if (serviceCount) serviceCount.textContent = visible + " " + (visible === 1 ? "service" : "services");
    };

    serviceButtons.forEach((button) => {
      button.addEventListener("click", () => {
        const filter = button.getAttribute("data-service-filter") || "all";
        const alreadyOn = button.getAttribute("aria-pressed") === "true" && filter !== "all";
        applyServiceFilter(alreadyOn ? "all" : filter);
      });
    });
  }

  // ---------- Scroll reveal ----------
  const revealItems = document.querySelectorAll(".reveal");

  if (revealItems.length) {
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
      form.querySelectorAll("[data-form-progress] li").forEach((item, itemIndex) => {
        item.classList.toggle("is-current", itemIndex === currentStep);
        item.classList.toggle("is-complete", itemIndex < currentStep);
      });
      if (moveFocus) steps[currentStep].querySelector("[data-step-title]").focus();
    };

    const validateCurrentStep = () => {
      const fields = steps[currentStep].querySelectorAll("input, select, textarea");
      for (const field of fields) {
        if (!field.checkValidity()) {
          const messages = {
            message: "Please tell us a little about your project.",
            name: "Please enter your full name.",
            email: "Please enter a valid email address.",
          };
          setStatus(messages[field.id] || field.validationMessage, true);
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
        if (steps.length) showStep(0, false);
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

  // ---------- Homepage hero rotator ----------
  const heroRotator = document.querySelector("[data-hero-rotator]");
  if (heroRotator) {
    const slides = Array.from(heroRotator.querySelectorAll("[data-hero-slide]"));
    const tabs = Array.from(heroRotator.querySelectorAll("[data-hero-tab]"));
    const cardTitle = heroRotator.querySelector("[data-hero-card-title]");
    const cardBody = heroRotator.querySelector("[data-hero-card-body]");
    const cardLink = heroRotator.querySelector("[data-hero-card-link]");
    let index = 0;
    let timer = 0;
    let paused = false;

    const loadSlide = (slide) => {
      const pending = slide.getAttribute("data-src");
      if (pending && !slide.getAttribute("src")) {
        slide.setAttribute("src", pending);
        slide.removeAttribute("data-src");
      }
    };

    const showSlide = (next) => {
      if (!slides.length) return;
      index = (next + slides.length) % slides.length;
      slides.forEach((slide, slideIndex) => {
        const active = slideIndex === index;
        if (active) loadSlide(slide);
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", active ? "false" : "true");
      });
      loadSlide(slides[(index + 1) % slides.length]);
      tabs.forEach((tab, tabIndex) => {
        const active = tabIndex === index;
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", active ? "true" : "false");
        tab.tabIndex = active ? 0 : -1;
      });
      const current = tabs[index];
      if (current && cardTitle && cardBody && cardLink) {
        cardTitle.textContent = current.getAttribute("data-title") || "";
        cardBody.textContent = current.getAttribute("data-body") || "";
        cardLink.setAttribute("href", current.getAttribute("data-href") || "/services");
        cardLink.innerHTML = (current.getAttribute("data-link-label") || "View service") + ' <span aria-hidden="true">&rarr;</span>';
      }
    };

    const stop = () => {
      if (timer) window.clearInterval(timer);
      timer = 0;
    };

    const start = () => {
      stop();
      if (reducedMotion || paused || slides.length < 2) return;
      timer = window.setInterval(() => showSlide(index + 1), 5600);
    };

    const pause = () => {
      paused = true;
      stop();
    };

    const resume = () => {
      paused = false;
      start();
    };

    tabs.forEach((tab, tabIndex) => {
      tab.addEventListener("click", (event) => {
        showSlide(tabIndex);
        if (event.detail > 0) {
          tab.blur();
          if (!heroRotator.matches(":hover")) resume();
        }
      });
      tab.addEventListener("keydown", (event) => {
        let next = null;
        if (event.key === "ArrowRight" || event.key === "ArrowDown") next = tabIndex + 1;
        if (event.key === "ArrowLeft" || event.key === "ArrowUp") next = tabIndex - 1;
        if (event.key === "Home") next = 0;
        if (event.key === "End") next = tabs.length - 1;
        if (next === null) return;
        event.preventDefault();
        const target = (next + tabs.length) % tabs.length;
        showSlide(target);
        tabs[target].focus();
      });
    });

    heroRotator.addEventListener("mouseenter", pause);
    heroRotator.addEventListener("mouseleave", resume);
    heroRotator.addEventListener("focusin", pause);
    heroRotator.addEventListener("focusout", (event) => {
      if (!heroRotator.contains(event.relatedTarget)) resume();
    });

    window.setTimeout(() => {
      slides.slice(1).forEach(loadSlide);
    }, 900);

    showSlide(0);
    start();
  }

  const marquee = document.querySelector(".marquee");
  if (marquee && "IntersectionObserver" in window) {
    const marqueeObserver = new IntersectionObserver((entries) => {
      marquee.classList.toggle("is-paused", !entries.some((entry) => entry.isIntersecting));
    });
    marqueeObserver.observe(marquee);
  }

  const mapSheet = document.querySelector("[data-map-sheet]");
  const syncMapSheet = (pin) => {
    if (!mapSheet) return;
    const card = pin && pin.querySelector(".map-card");
    if (!pin || !pin.open || !card) {
      mapSheet.hidden = true;
      mapSheet.innerHTML = "";
      return;
    }
    mapSheet.innerHTML = card.innerHTML;
    mapSheet.hidden = false;
    mapSheet.scrollIntoView({ block: "nearest", behavior: reducedMotion ? "auto" : "smooth" });
  };

  const openMapPin = (id) => {
    const pin = document.querySelector('[data-map-pin="' + id + '"]');
    if (!pin) return;
    document.querySelectorAll(".map-pin[open]").forEach((other) => {
      if (other !== pin) other.open = false;
    });
    pin.open = true;
    pin.scrollIntoView({ block: "center", inline: "nearest", behavior: reducedMotion ? "auto" : "smooth" });
    const summary = pin.querySelector("summary");
    summary && summary.focus();
    document.querySelectorAll("[data-map-jump]").forEach((button) => {
      button.classList.toggle("is-active", button.getAttribute("data-map-jump") === id);
    });
    syncMapSheet(pin);
  };

  document.querySelectorAll(".map-pin").forEach((pin) => {
    pin.addEventListener("toggle", () => {
      if (!pin.open) {
        if (![...document.querySelectorAll(".map-pin")].some((item) => item.open)) syncMapSheet(null);
        return;
      }
      document.querySelectorAll(".map-pin[open]").forEach((other) => {
        if (other !== pin) other.open = false;
      });
      const id = pin.getAttribute("data-map-pin");
      document.querySelectorAll("[data-map-jump]").forEach((button) => {
        button.classList.toggle("is-active", button.getAttribute("data-map-jump") === id);
      });
      syncMapSheet(pin);
    });
  });
  document.querySelectorAll("[data-map-jump]").forEach((button) => {
    button.addEventListener("click", () => openMapPin(button.getAttribute("data-map-jump")));
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    document.querySelectorAll(".map-pin[open]").forEach((pin) => {
      pin.open = false;
    });
  });
})();
