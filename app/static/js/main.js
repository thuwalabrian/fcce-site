(function () {
  "use strict";

  // ---------- Mobile navigation ----------
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");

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

    document.addEventListener("click", (event) => {
      if (nav.classList.contains("is-open") && !nav.contains(event.target) && !toggle.contains(event.target)) {
        setOpen(false);
      }
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 980 && nav.classList.contains("is-open")) setOpen(false);
    });
  }

  // ---------- Header, reading progress, stat count-up ----------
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
      if (document.body.classList.contains("page-home")) {
        const phase = scrollable > 0 ? Math.min(1, Math.max(0, y / scrollable)) : 0;
        document.documentElement.style.setProperty("--phase", phase.toFixed(3));
      }
    }
    if (typeof updateEnergy === "function") updateEnergy();
  };

  if (header || progress) {
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  const countNodes = document.querySelectorAll("[data-count]");
  if (countNodes.length) {
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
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

  const motionOK = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function updateEnergy() {
    const svg = document.querySelector("[data-energy-line]");
    const path = document.querySelector("[data-energy-path]");
    const nodes = Array.from(document.querySelectorAll("[data-energy-node]"));
    const main = document.querySelector("main");
    if (!svg || !path || nodes.length < 2 || !main) return;
    const width = main.offsetWidth;
    const height = main.offsetHeight;
    svg.setAttribute("viewBox", "0 0 " + width + " " + height);
    const mainBox = main.getBoundingClientRect();
    const points = nodes.map((node) => {
      const box = node.getBoundingClientRect();
      return {
        node: node,
        x: box.left - mainBox.left + box.width / 2,
        y: box.top - mainBox.top + box.height / 2,
      };
    });
    let d = "M " + points[0].x + " " + points[0].y;
    for (let index = 1; index < points.length; index += 1) {
      const previous = points[index - 1];
      const current = points[index];
      const mid = (previous.y + current.y) / 2;
      d += " C " + previous.x + " " + mid + ", " + current.x + " " + mid + ", " + current.x + " " + current.y;
    }
    path.setAttribute("d", d);
    const length = path.getTotalLength();
    const start = points[0].y;
    const end = points[points.length - 1].y;
    const viewMid = (window.scrollY || 0) + window.innerHeight * 0.62;
    const mainTop = mainBox.top + (window.scrollY || 0);
    const travelled = viewMid - mainTop;
    const allowMotion = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const progress = allowMotion ? Math.min(1, Math.max(0, (travelled - start) / (end - start || 1))) : 1;
    path.style.strokeDasharray = String(length);
    path.style.strokeDashoffset = String(length * (1 - progress));
    const reached = start + (end - start) * progress;
    points.forEach((point) => point.node.classList.toggle("is-lit", point.y <= reached + 8));
  }

  if (document.querySelector("[data-energy-line]")) {
    updateEnergy();
    window.addEventListener("resize", updateEnergy);
    window.addEventListener("load", updateEnergy);
    if (!document.querySelector("[data-scroll-progress]")) {
      window.addEventListener("scroll", updateEnergy, { passive: true });
    }
  }

  const heroCanvas = document.querySelector("[data-hero-current]");
  const hero = document.querySelector(".hero");
  if (heroCanvas && hero && motionOK) {
    const context = heroCanvas.getContext("2d", { alpha: true });
    const particles = Array.from({ length: 32 }, () => ({
      t: Math.random(),
      speed: 0.0015 + Math.random() * 0.0028,
      lane: Math.random(),
      size: 1.1 + Math.random() * 1.6,
    }));
    let inView = true;
    let pageVisible = true;
    let frame = 0;
    const resizeCanvas = () => {
      const rect = hero.getBoundingClientRect();
      const ratio = Math.min(window.devicePixelRatio || 1, 1.5);
      heroCanvas.width = Math.max(1, Math.round(rect.width * ratio));
      heroCanvas.height = Math.max(1, Math.round(rect.height * ratio));
      context.setTransform(ratio, 0, 0, ratio, 0, 0);
    };
    const draw = () => {
      frame = 0;
      if (!inView || !pageVisible) return;
      const rect = hero.getBoundingClientRect();
      const width = rect.width;
      const height = rect.height;
      context.clearRect(0, 0, width, height);
      context.lineWidth = 1;
      for (let lane = 0; lane < 4; lane += 1) {
        context.beginPath();
        context.strokeStyle = "rgba(215, 232, 176, 0.18)";
        const y = height * (0.28 + lane * 0.14);
        context.moveTo(width * 0.02, y);
        context.bezierCurveTo(width * 0.16, y - 26, width * 0.28, y + 30, width * 0.46, y - 6);
        context.stroke();
      }
      particles.forEach((particle) => {
        particle.t += particle.speed;
        if (particle.t > 1) particle.t = 0;
        const lane = Math.floor(particle.lane * 4);
        const yBase = height * (0.28 + lane * 0.14);
        const t = particle.t;
        const x = width * (0.02 + t * 0.44);
        const wave = Math.sin(t * Math.PI) * (lane % 2 === 0 ? -22 : 26);
        const y = yBase + wave * Math.sin(t * Math.PI);
        context.beginPath();
        context.fillStyle = t > 0.75 ? "rgba(232, 184, 92, 0.75)" : "rgba(215, 232, 176, 0.7)";
        context.arc(x, y, particle.size, 0, Math.PI * 2);
        context.fill();
      });
      frame = window.requestAnimationFrame(draw);
    };
    const start = () => {
      if (!frame && inView && pageVisible) frame = window.requestAnimationFrame(draw);
    };
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);
    if ("IntersectionObserver" in window) {
      const watcher = new IntersectionObserver((entries) => {
        inView = entries.some((entry) => entry.isIntersecting);
        start();
      });
      watcher.observe(hero);
    }
    document.addEventListener("visibilitychange", () => {
      pageVisible = document.visibilityState === "visible";
      start();
    });
    start();
  }

  document.querySelectorAll(".map-pin").forEach((pin) => {
    pin.addEventListener("toggle", () => {
      if (!pin.open) return;
      document.querySelectorAll(".map-pin[open]").forEach((other) => {
        if (other !== pin) other.open = false;
      });
    });
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    document.querySelectorAll(".map-pin[open]").forEach((pin) => {
      pin.open = false;
    });
  });
})();