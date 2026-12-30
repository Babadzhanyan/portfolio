(() => {
  "use strict";

  const root = document.documentElement;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const revealItems = [...document.querySelectorAll(".reveal,[data-stagger]")];
  document.querySelectorAll("[data-stagger]").forEach((group) => {
    [...group.children].forEach((child, index) => child.style.setProperty("--i", String(Math.min(index, 5))));
  });

  if (!reduceMotion && "IntersectionObserver" in window && revealItems.length) {
    root.classList.add("reveal-ready");
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("in");
        revealObserver.unobserve(entry.target);
      });
    }, { threshold: 0.05, rootMargin: "0px 0px 180px 0px" });

    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add("in"));
  }

  const readingItems = [...document.querySelectorAll("[data-reveal]")];
  if (!reduceMotion && "IntersectionObserver" in window && readingItems.length) {
    const readingObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("reading-arrived");
        readingObserver.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -4% 0px" });
    readingItems.forEach((item) => readingObserver.observe(item));
  }

  const contact = document.getElementById("contact");
  const navLinks = [...document.querySelectorAll(".nav-links a[href^='#'], .nav-resume-utility[href^='#']")];
  const navSections = navLinks
    .map((link) => ({ link, section: document.querySelector(link.getAttribute("href")) }))
    .filter((item) => item.section);

  const setActiveNav = (activeLink = null) => {
    navLinks.forEach((link) => {
      const active = activeLink === link;
      link.classList.toggle("active", Boolean(active));
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  };

  if (navSections.length) {
    let navPending = false;
    const updateActiveNav = () => {
      navPending = false;
      const navHeight = document.querySelector(".site-nav")?.getBoundingClientRect().height || 64;
      const anchor = Math.max(navHeight + 28, (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0) + 4);
      let current = null;
      let nearest = -Infinity;
      navSections.forEach((item) => {
        const top = item.section.getBoundingClientRect().top;
        if (top <= anchor && top > nearest) {
          nearest = top;
          current = item;
        }
      });
      const contactItem = navSections.find((item) => item.section === contact);
      const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4;
      if (contactItem && atEnd && contact.getBoundingClientRect().top < window.innerHeight) {
        // Several short sections can share the same final scroll position. Respect the visited link there.
        const destination = navSections.find(item => item.link.hash === location.hash);
        const bounds = destination?.section.getBoundingClientRect();
        current = bounds && bounds.top >= navHeight - 1 && bounds.top < innerHeight ? destination : contactItem;
      }
      setActiveNav(current?.link || null);
    };
    const queueActiveNav = () => {
      if (navPending) return;
      navPending = true;
      window.requestAnimationFrame(updateActiveNav);
    };
    window.addEventListener("scroll", queueActiveNav, { passive: true });
    window.addEventListener("resize", queueActiveNav, { passive: true });
    window.addEventListener("load", queueActiveNav, { once: true });
    window.addEventListener("hashchange", queueActiveNav);
    window.addEventListener("pageshow", queueActiveNav);
    document.fonts?.ready.then(queueActiveNav);
    navLinks.forEach((link) => link.addEventListener("click", () => setActiveNav(link)));
    updateActiveNav();
  }

  const navSentinel = document.getElementById("navsentinel");
  if (navSentinel && "IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      root.classList.toggle("scrolled", !entry.isIntersecting);
    }, { threshold: 0 }).observe(navSentinel);
  } else {
    root.classList.add("scrolled");
  }

  const rails = [...document.querySelectorAll("[data-rail]")];
  if (rails.length) {
    const syncRail = (node) => {
      const max = node.scrollWidth - node.clientWidth;
      const ratio = max > 4 ? node.scrollLeft / max : -1;
      node.dataset.edge = ratio < 0 ? "none" : ratio < 0.02 ? "start" : ratio > 0.98 ? "end" : "mid";
    };
    let railPending = false;
    const syncAllRails = () => {
      railPending = false;
      rails.forEach(syncRail);
    };
    const queueRails = () => {
      if (railPending) return;
      railPending = true;
      window.requestAnimationFrame(syncAllRails);
    };
    rails.forEach((node) => node.addEventListener("scroll", queueRails, { passive: true }));
    window.addEventListener("resize", queueRails, { passive: true });
    syncAllRails();
  }

  // iOS не применяет :active к элементам без обработчика касания
  document.addEventListener("touchstart", () => {}, { passive: true });

  const english = document.documentElement.lang.startsWith("en");

  const menuButton = document.querySelector(".nav-menu");
  const menu = document.getElementById("navmenu");
  if (menuButton && menu) {
    const setMenu = (open, focusFirst = false) => {
      menu.classList.toggle("open", open);
      menuButton.setAttribute("aria-expanded", String(open));
      menuButton.setAttribute("aria-label", english ? (open ? "Close menu" : "Open menu") : (open ? "Закрыть меню" : "Открыть меню"));
      if (open && focusFirst) menu.querySelector("a")?.focus({ preventScroll: true });
    };
    menuButton.addEventListener("click", () => {
      const open = !menu.classList.contains("open");
      setMenu(open, open);
    });
    menu.querySelectorAll("a").forEach(link => link.addEventListener("click", event => {
      if (!menu.classList.contains("open") || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const hash = link.getAttribute("href");
      const section = hash?.startsWith("#") && document.getElementById(hash.slice(1));
      setMenu(false);
      if (!section) return;
      event.preventDefault();
      if (location.hash !== hash) history.pushState(null, "", hash);
      requestAnimationFrame(() => {
        // Transfer focus before scrolling, including when returning to the same hash on iOS.
        if (!section.hasAttribute("tabindex")) section.tabIndex = -1;
        section.focus({ preventScroll: true });
        section.scrollIntoView({ behavior: "instant", block: "start" });
      });
    }));
    document.addEventListener("click", (event) => {
      if (menu.classList.contains("open") && !event.target.closest(".site-nav")) setMenu(false);
    });
    menu.addEventListener("focusout", event => {
      const next = event.relatedTarget;
      if (next && next !== menuButton && !menu.contains(next) && menu.classList.contains("open")) setMenu(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !menu.classList.contains("open")) return;
      setMenu(false);
      menuButton.focus();
    });
    window.addEventListener("resize", () => {
      if (getComputedStyle(menuButton).display === "none") setMenu(false);
    }, { passive: true });
  }

  let caseHook = null;
  let streamHook = null;

  // Keep the open example in the current history entry, including on a cold Back.
  const gallery = document.querySelector("#how .client-examples");
  gallery?.addEventListener("click", event => {
    const row = event.target.closest(".example-row, .hr-scene");
    if (!row || !event.target.closest("summary, a[href]")) return;
    const closing = row.open && event.target.closest("summary");
    const state = { ...history.state };
    const link = event.target.closest('.hr-scene a[data-event="sample_open"]');
    if (link && !event.metaKey && !event.ctrlKey && !event.altKey && !event.shiftKey) {
      const visit = { id: row.id, top: link.getBoundingClientRect().top, width: innerWidth,
        preview: link.classList.contains("hr-screen"), areas: [...selectedAreas].join(","),
        industries: [...selectedIndustries].join(","), all: allProjects ? "1" : "" };
      state.hrHome = visit;
      try { sessionStorage.setItem("hr:home", JSON.stringify(visit)); } catch (_) { /* Back still has history.state. */ }
    }
    history.replaceState(state, "", closing ? "#how" : "#" + row.id);
  });
  gallery?.addEventListener("change", event => {
    const panel = event.target.getAttribute("aria-controls");
    if (panel) history.replaceState(history.state, "", "#" + panel);
  });

  if (gallery) window.addEventListener("pageshow", async () => {
    let visit = history.state?.hrHome;
    try {
      visit ||= JSON.parse(sessionStorage.getItem("hr:home"));
      sessionStorage.removeItem("hr:home");
      for (const scene of gallery.querySelectorAll(".hr-scene")) {
        const saved = sessionStorage.getItem("hr:filters:" + scene.id);
        if (saved === null) continue;
        const url = new URL(scene.querySelector("a.primary").href);
        // An empty selection means the visitor explicitly cleared the initial team.
        for (const k of [...url.searchParams.keys()]) if (k !== "dashboard" && k !== "from") url.searchParams.delete(k);
        for (const [k,v] of new URLSearchParams(saved)) {
          if (/^(day|org|division|team|crew|role|level|rank|group|age|band|service|sex|country|year|shiftTeam|shift|job|status)$/.test(k) && /^\d{1,4}$/.test(v)
              || k === "month" && /^\d{4}-\d{2}$/.test(v)
              || k === "measure" && /^(overtime|absence|turn|working|above)$/.test(v)) url.searchParams.set(k, v);
        }
        for (const a of scene.querySelectorAll('a[data-event="sample_open"]')) a.href = url.href;
      }
    } catch (_) { /* Keep the original links if session storage is disabled. */ }
    if (!visit || location.hash !== "#" + visit.id) return;
    const scene = document.getElementById(visit.id);
    if (!scene?.matches("#how .hr-scene")) return;
    const state = { ...history.state };
    delete state.hrHome;
    history.replaceState(state, "");
    await document.fonts.ready;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (location.hash !== "#" + scene.id) return;
      const link = scene.querySelector(visit.preview ? ".hr-screen" : "a.primary");
      scene.querySelector("a.primary").focus({ preventScroll: true });
      if (visit.width === innerWidth && Number.isFinite(visit.top)) {
        window.scrollBy({top: link.getBoundingClientRect().top - visit.top, behavior: "instant"});
      } else link.scrollIntoView({block: "center", behavior: "instant"});
    }));
  });

  const openHashTarget = (scrollToTarget = false) => {
    if (!window.location.hash || window.location.hash.length < 2) return;
    if (window.location.hash.startsWith("#stream-") && streamHook) {
      streamHook(window.location.hash.slice(8), scrollToTarget);
      return;
    }
    let target = null;
    try {
      target = document.querySelector(window.location.hash);
    } catch (_) {
      return;
    }
    if (!target) return;
    if (target.matches("#how .hr-scene")) {
      const radio = document.getElementById(target.id.replace("scene-", "show-"));
      if (radio) radio.checked = true;
      target = target.closest("#how");
    }
    if (target.dataset.caseTarget) {
      target = document.getElementById(target.dataset.caseTarget) || target;
      if (target.classList.contains("case-card")) history.replaceState(null, "", `#${target.id}`);
    }
    if (target.classList.contains("company-anchor")) {
      streamHook?.(null, false);
      document.getElementById("services")?.scrollIntoView({ behavior: "instant", block: "start" });
      return;
    }
    if (target.id === "services") {
      streamHook?.(null, false);
      if (scrollToTarget && results && restoreCatalogue()) return;
      if (scrollToTarget && results && !target.classList.contains("is-featured")) {
        // WebKit can apply its fragment scroll after the first frame on a language switch.
        requestAnimationFrame(alignResults);
        return;
      }
    }
    if (target.classList.contains("case-card") && caseHook) {
      caseHook(target, scrollToTarget);
      return;
    }
    let disclosure = target.matches("details")
      ? target
      : target.closest("details");
    while (disclosure) {
      disclosure.open = true;
      disclosure = disclosure.parentElement?.closest("details");
    }
    let revealParent = target;
    while (revealParent) {
      if (revealParent.classList?.contains("reveal")) revealParent.classList.add("in");
      revealParent = revealParent.parentElement;
    }
    target.querySelectorAll?.(".reveal").forEach((item) => item.classList.add("in"));
    if (scrollToTarget) {
      window.requestAnimationFrame(() => {
        target.scrollIntoView({ behavior: "instant", block: "start" });
      });
    }
  };
  // Back from a case restores the saved list position, even when its hash is #services.
  window.addEventListener("hashchange", event => openHashTarget(!new URL(event.oldURL || location.href).hash.startsWith("#case-")));
  window.addEventListener("load", () => openHashTarget(true), { once: true });

  const mobileCta = document.querySelector(".mobile-cta");
  const heroCta = document.querySelector("[data-placement='hero']");
  if (mobileCta && "IntersectionObserver" in window) {
    const blockers = [heroCta, contact, document.querySelector(".footer"), document.querySelector(".stream-tabs"), document.getElementById("industries")].filter(Boolean);
    const blockerState = new Map(blockers.map((element) => {
      const box = element.getBoundingClientRect();
      return [element, box.bottom > 0 && box.top < window.innerHeight];
    }));
    const updateMobileCta = () => {
      mobileCta.classList.toggle("hide", window.innerHeight < 520 || [...blockerState.values()].some(Boolean));
    };
    const mobileCtaObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => blockerState.set(entry.target, entry.isIntersecting));
      updateMobileCta();
    }, { threshold: 0.12 });
    blockers.forEach((element) => mobileCtaObserver.observe(element));
    updateMobileCta();
  } else if (mobileCta) {
    mobileCta.classList.add("hide");
  }

  const tooltip = document.getElementById("tip");
  let tooltipOwner = null;
  let tooltipClickOwner = null;
  const positionTooltip = (owner) => {
    if (!tooltip || !owner) return;
    tooltip.textContent = document.getElementById(owner.getAttribute("aria-describedby"))?.textContent || owner.dataset.definition || "";
    tooltip.classList.add("show");
    tooltip.setAttribute("aria-hidden", "false");
    tooltip.style.left = "0px";
    tooltip.style.top = "0px";
    tooltipOwner = owner;
    requestAnimationFrame(() => place(owner));
  };
  const place = (owner) => {
    if (!tooltip || tooltipOwner !== owner) return;
    const ownerBox = owner.getBoundingClientRect();
    const tipWidth = tooltip.offsetWidth;
    const tipHeight = tooltip.offsetHeight;
    const left = Math.min(Math.max(8, ownerBox.left), window.innerWidth - tipWidth - 8);
    const below = owner.dataset.tipPlacement === "below";
    let top = below ? ownerBox.bottom + 10 : ownerBox.top - tipHeight - 10;
    if (top < 8) top = ownerBox.bottom + 10;
    if (top + tipHeight > window.innerHeight - 8) top = Math.max(8, ownerBox.top - tipHeight - 10);
    tooltip.style.left = `${left}px`;
    tooltip.style.top = `${Math.min(top, window.innerHeight - tipHeight - 8)}px`;
  };
  const hideTooltip = () => {
    if (tooltip) {
      tooltip.classList.remove("show");
      tooltip.setAttribute("aria-hidden", "true");
    }
    tooltipOwner = null;
    tooltipClickOwner = null;
  };

  document.addEventListener("pointerover", (event) => {
    if (event.target.closest && event.target.closest("#tip")) return;
    if (event.pointerType && event.pointerType !== "mouse") return;
    const owner = event.target.closest(".tooltip-term");
    if (owner) positionTooltip(owner);
    else if (tooltipOwner) hideTooltip();
  });
  document.addEventListener("focusin", (event) => {
    if (event.target.closest && event.target.closest("#tip")) return;
    const owner = event.target.closest(".tooltip-term");
    if (owner) positionTooltip(owner);
    else hideTooltip();
  });
  document.addEventListener("click", (event) => {
    const owner = event.target.closest(".tooltip-term");
    if (!owner || event.target.closest("a[href]")) {
      hideTooltip();
      return;
    }
    event.preventDefault();
    event.stopPropagation();
    if (tooltipClickOwner === owner && tooltipOwner === owner && tooltip.classList.contains("show")) {
      hideTooltip();
      return;
    }
    positionTooltip(owner);
    tooltipClickOwner = owner;
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") hideTooltip();
  });
  window.addEventListener("wheel", hideTooltip, { passive: true });
  window.addEventListener("touchmove", hideTooltip, { passive: true });
  window.addEventListener("scrollend", () => {
    if (tooltipOwner === document.activeElement) { place(tooltipOwner); return; }
    hideTooltip();
  }, { passive: true });

  const track = (name, properties) => {
    try {
      const viewport = window.innerWidth <= 390 ? "mobile_narrow" : window.innerWidth <= 768 ? "mobile" : window.innerWidth <= 1024 ? "tablet" : "desktop";
      const eventProperties = { ...properties, viewport };
      if (typeof window.__track === "function") window.__track(name, eventProperties);
      window.dispatchEvent(new CustomEvent("portfolio:track", {
        detail: { name, properties: eventProperties }
      }));
    } catch (_) {
      // Аналитика является необязательным подключаемым слоем
    }
  };

  document.addEventListener("click", event => {
    const element = event.target.closest("[data-event]");
    if (element) track(element.dataset.event, {
      channel: element.dataset.channel || "",
      placement: element.dataset.placement || ""
    });
  });

  // Keep the full-size page link usable on its own.
  const atlas = document.getElementById("case-atlas");
  if (atlas) {
    const pages = [...atlas.querySelectorAll("[data-page]")];
    const sheet = atlas.querySelector("img");
    const show = button => {
      for (const step of pages) step.setAttribute("aria-pressed", String(step === button));
      sheet.parentElement.href = sheet.src = button.dataset.page;
      sheet.alt = button.textContent;
      atlas.querySelector("p").textContent = button.dataset.finding;
    };
    for (const button of pages) button.addEventListener("click", () => show(button));
    for (const link of document.querySelectorAll("[data-mentor]")) {
      link.addEventListener("click", event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const panel = document.getElementById(link.dataset.mentor);
        if (panel === atlas) show(pages[0]);
        panel.showModal();
        event.preventDefault();
      });
    }
  }

  // Rebuild every link from the recipient only. Switching cases must replace the old draft.
  function setEnquiry(link, subject, message, recipient = link.href) {
    const email = link.dataset.channel === "email";
    const body = encodeURIComponent(email ? message.replace(/\r?\n/g, "\r\n") : message);
    link.href = recipient.split("?")[0] + (email ? "?subject=" + encodeURIComponent(subject) + "&body=" : "?text=") + body;
  }

  // Use only known public topics. The query string never supplies free text for a draft.
  const topics = document.getElementById("coaching-topics");
  const projectTarget = document.getElementById("project");
  const serviceLanguage = document.querySelector(".service-lang a");
  if (serviceLanguage && document.getElementById("portfolio-contact")) {
    const syncSection = () => {
      serviceLanguage.hash = ["#contact", "#portfolio-contact"].includes(location.hash) ? location.hash : "";
    };
    syncSection();
    window.addEventListener("hashchange", syncSection);
  }
  if (serviceLanguage && !projectTarget && document.getElementById("test-question")) {
    const followCaseSection = () => {
      serviceLanguage.hash = ["#project-options", "#test-question"].includes(location.hash) ? location.hash : "";
    };
    followCaseSection();
    window.addEventListener("hashchange", followCaseSection);
  }
  if (topics || projectTarget) {
    const en = root.lang === "en";
    const canonical = document.querySelector('link[rel="canonical"]').href;
    const other = serviceLanguage;
    const params = new URLSearchParams(location.search);
    const exercises = {
      pharmacy: ["Рентабельность аптечной сети", "Pharmacy chain profitability"],
      payback: ["Окупаемость производственной линии", "Production line payback"]
    };
    const worksheets = {
      "fmcg-buy-side": ["Долговая нагрузка при покупке завода", "Debt capacity in an acquisition"],
      "product-mix-margin": ["Маржа за час работы упаковочной линии", "Contribution per packing hour"],
      "steel-transformation": ["План выпуска стали", "Steel production planning"],
      "b2b-saas": ["План продаж подписок", "Subscription sales planning"],
      "procurement-ai": ["Приёмка ИИ в закупках", "Testing AI in procurement"],
      "agribusiness-digital-portfolio": ["Приоритеты цифровых проектов", "Digital project prioritisation"],
      "yandex-sales": ["Отставание от плана продаж", "Sales shortfall analysis"],
      "developer-workforce": ["Загрузка и численность команды", "Workload and staffing"]
    };
    const example = params.get("example");
    const exercise = topics && Object.hasOwn(exercises, example);
    const slug = topics ? params.get("case") : new URL(canonical).pathname.split("/").at(-2);
    const catalogue = topics ? JSON.parse(topics.textContent) : worksheets;
    const valid = Object.hasOwn(catalogue, slug);
    const sheet = valid && Object.hasOwn(worksheets, slug) && (projectTarget || params.get("sheet") === "1");
    if (exercise || valid) {
      const pair = exercise ? exercises[example] : sheet ? worksheets[slug] : null;
      const title = pair ? pair[Number(en)] : catalogue[slug];
      const project = Boolean(projectTarget) || (exercise && params.get("intent") === "project");
      const label = project ? (en ? "Discuss a project" : "Обсудить проект") : (en ? "Book a session" : "Записаться на занятие");
      const subject = (project ? (en ? "Project enquiry" : "Обсуждение проекта") : (en ? "Case coaching" : "Разбор кейса"))
        + (en ? " – " + title : " «" + title + "»");
      const source = exercise ? canonical + (example === "pharmacy" ? "#pharmacy" : "#example")
        : projectTarget ? canonical : new URL("../../cases/" + slug + "/", canonical).href;
      const panel = projectTarget ? projectTarget.parentElement : contact;
      const channels = [...panel.querySelectorAll("a[data-channel]")];
      const original = channels.map(link => link.href);
      const projectCopy = en
        ? "Hi Konstantin,\n\nI’d like to discuss a similar project. What information would help you assess the scope?"
        : "Константин, добрый день!\n\nХочу обсудить похожий проект. Какие данные подготовить для оценки объёма работ?";
      const projectLink = document.querySelector('a[href="#project-options"]');
      const coaching = document.querySelector(".case-coaching");
      const caseLesson = coaching?.href;
      function setDrafts() {
        const useExample = !projectTarget || location.hash === "#project";
        other.hash = ["#contact", "#project", "#project-options", "#test-question"].includes(location.hash) ? location.hash : "";
        if (projectLink) projectLink.setAttribute("href", useExample ? "#project" : "#project-options");
        if (coaching) coaching.href = useExample ? caseLesson + "&sheet=1#contact" : caseLesson;
        channels.forEach((link, index) => {
          const href = original[index];
          if (!useExample) { link.href = href; return; }
          const email = link.dataset.channel === "email";
          const message = project ? projectCopy : new URL(href).searchParams.get(email ? "body" : "text");
          const draft = message + "\n\n" + subject + "\n" + source;
          setEnquiry(link, subject, draft, href);
        });
      }
      if (projectTarget) {
        projectTarget.lastChild.textContent = title;
      } else {
        other.search = exercise ? "?example=" + example + (project ? "&intent=project" : "")
          : "?case=" + slug + (sheet ? "&sheet=1" : "");
        const heading = contact.querySelector("h2");
        heading.textContent = subject;
        if (pair) {
          const action = document.createElement("strong");
          action.className = "enquiry-label";
          action.textContent = label;
          heading.before(action);
          heading.textContent = title;
          contact.querySelector("p").textContent = project
            ? (en ? "Tell me about the decision you face and the numbers you want to check." : "Опишите, какое решение предстоит принять и какие цифры хотите проверить")
            : (en ? "Send me your question and a time that works for you. I’ll reply with the fee and available times."
              : "Пришлите вопрос и удобное время. В ответ я предложу время занятия и назову стоимость");
          contact.parentElement.prepend(contact);
          document.querySelector('.service-intro a[href="#contact"]').textContent = label;
        }
      }
      setDrafts();
      window.addEventListener("hashchange", setDrafts);
    }
  }

  const studies = [...document.querySelectorAll(".case-card")];
  const cases = studies.filter(card => !card.dataset.parentCase);
  const projectOf = card => card.dataset.parentCase ? document.getElementById(card.dataset.parentCase) : card;
  const members = new Map(cases.map(card => [card, [card]]));
  studies.filter(card => card.dataset.parentCase).forEach(card => members.get(projectOf(card)).push(card));
  let enquiryCase = "";
  // Язык сохраняет фильтры и адрес текущего раздела
  if (cases.length) document.querySelectorAll(".lang-toggle a[hreflang], a[data-language-switch]").forEach(link => {
    const destination = link.getAttribute("href");
    const syncLanguageTarget = () => {
      const target = new URL(destination, location.href);
      const current = new URL(location.href);
      ["v", "areas", "industries", "all"].forEach(key => {
        if (current.searchParams.has(key)) target.searchParams.set(key, current.searchParams.get(key));
      });
      target.hash = current.hash;
      if (target.hash === "#contact" && enquiryCase) target.searchParams.set("case", enquiryCase);
      link.href = target.href;
    };
    ["pointerdown", "click", "auxclick", "contextmenu"].forEach(event => link.addEventListener(event, syncLanguageTarget));
    syncLanguageTarget();
  });

  const careerPage = document.body.classList.contains("career");
  if (careerPage) document.querySelectorAll("a.career-all-projects").forEach(link => {
    const target = new URL(link.href);
    target.searchParams.set("all", "1");
    link.href = target.href;
  });
  // Article links keep their canonical fallback for direct visits, new tabs and blocked storage.
  const visitKey = "portfolio:catalogue";
  const articleBack = document.querySelector('a[data-catalogue-return], .service-actions a[href^="../../#case-"]');
  if (articleBack && document.referrer && /\/cases\/[a-z0-9-]+\/$/.test(location.pathname)) {
    const catalogueURL = new URL("../../", location.href);
    const referrer = new URL(document.referrer);
    const fallback = new URL(articleBack.href);
    const translated = referrer.pathname === serviceLanguage?.pathname;
    const fromCatalogue = referrer.pathname.replace(/index\.html$/, "") === catalogueURL.pathname;
    if (referrer.origin === location.origin && (fromCatalogue || translated) &&
        fallback.origin === location.origin && fallback.pathname === catalogueURL.pathname &&
        /^#case-[a-z0-9-]+$/.test(fallback.hash)) {
      try {
        const visit = history.state?.catalogueVisit || JSON.parse(sessionStorage.getItem(visitKey));
        if (visit?.article === location.pathname && visit.id === fallback.hash.slice(1) &&
            (!translated || visit.from === referrer.pathname)) {
          const selection = translated ? new URLSearchParams(visit.filters) : referrer.searchParams;
          const allowed = {
            areas: ["strategy", "transformation", "efficiency", "deals"],
            industries: ["manufacturing", "consumer", "finance", "telecom", "transport", "realestate", "media", "technology", "public", "professional"]
          };
          for (const [key, values] of Object.entries(allowed)) {
            const chosen = (selection.get(key) || "").split(",").filter(value => values.includes(value));
            if (chosen.length) catalogueURL.searchParams.set(key, chosen.join(","));
          }
          if (selection.get("all") === "1") catalogueURL.searchParams.set("all", "1");
          // Pass the validated filters and card offset only to this case's translation.
          serviceLanguage?.addEventListener("click", () => {
            const next = { ...visit, from: location.pathname, article: serviceLanguage.pathname, filters: catalogueURL.search };
            try { sessionStorage.setItem(visitKey, JSON.stringify(next)); } catch (_) { /* Keep the canonical fallback. */ }
          });
          catalogueURL.hash = "services";
          history.replaceState({ catalogueVisit: visit }, "");
          articleBack.addEventListener("click", () => {
            try { sessionStorage.setItem(visitKey, JSON.stringify(visit)); } catch (_) { /* Optional position. */ }
          });
          articleBack.href = catalogueURL.href;
          articleBack.textContent = english ? "Back to selected projects" : "К выбранным проектам";
        }
      } catch (_) { /* Keep the original deep link. */ }
    }
  }

  const controls = document.querySelector(".catalogue-controls");
  const industryPanel = document.getElementById("industries");
  const industryToggle = document.querySelector(".industry-mobile-toggle");
  const industryApply = industryPanel?.querySelector("[data-apply-industries]");
  const mobileFilters = matchMedia("(max-width: 900px)");
  const industryDialog = document.getElementById("industryDialog");
  const desktopIndustryHost = industryPanel?.parentElement;
  const mobileIndustriesOpen = () => Boolean(industryDialog?.open);
  const closeIndustries = (returnFocus = true) => {
    if (!mobileIndustriesOpen()) return;
    industryDialog.close();
    readFilters();
    industryToggle.setAttribute("aria-expanded", "false");
    if (returnFocus && mobileFilters.matches) industryToggle.focus({ preventScroll: true });
  };
  // A media query can hide the desktop checkbox before matchMedia dispatches its event.
  let industryFocus = null;
  if (industryPanel) {
    document.addEventListener("focusin", event => {
      industryFocus = industryPanel.contains(event.target) ? event.target : null;
    });
    document.addEventListener("pointerdown", event => {
      if (!industryPanel.contains(event.target)) industryFocus = null;
    });
  }
  const placeIndustries = () => {
    if (!industryDialog || !industryPanel) return;
    const wasOpen = mobileIndustriesOpen();
    const active = industryPanel.contains(document.activeElement) ? document.activeElement : industryFocus;
    const selected = industryPanel.querySelector("input:checked");
    if (wasOpen) writeFilters("push");
    closeIndustries(false);
    if (mobileFilters.matches) {
      industryDialog.append(industryPanel);
    } else {
      desktopIndustryHost.insertBefore(industryPanel, industryDialog);
    }
    // On touch screens the native checkbox covers its full labelled tile.
    industryPanel.querySelectorAll("input").forEach(input => input.classList.toggle("sr-only", !mobileFilters.matches));
    if (wasOpen || active) {
      const target = mobileFilters.matches ? industryToggle
        : active?.matches("input") ? active : selected || industryPanel.querySelector("input");
      target?.focus({ preventScroll: true });
      (target?.closest("label") || target)?.scrollIntoView({ block: "nearest", behavior: "instant" });
    }
  };
  placeIndustries();
  mobileFilters.addEventListener("change", placeIndustries);
  industryToggle?.addEventListener("click", () => {
    if (!mobileFilters.matches || mobileIndustriesOpen()) return;
    industryDialog.showModal();
    industryToggle.setAttribute("aria-expanded", "true");
    const option = industryPanel.querySelector("input:checked") || industryPanel.querySelector("input");
    option?.focus({ preventScroll: true });
    option?.closest("label")?.scrollIntoView({ block: "nearest", behavior: "instant" });
  });
  industryDialog?.addEventListener("cancel", event => {
    event.preventDefault();
    closeIndustries();
  });
  const onIndustryBackdrop = event => {
    if (event.target !== industryDialog) return false;
    const box = industryDialog.getBoundingClientRect();
    return event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom;
  };
  let startedOnIndustryBackdrop = false;
  industryDialog?.addEventListener("pointerdown", event => {
    startedOnIndustryBackdrop = onIndustryBackdrop(event);
  });
  industryDialog?.addEventListener("click", event => {
    if (startedOnIndustryBackdrop && onIndustryBackdrop(event)) closeIndustries();
    startedOnIndustryBackdrop = false;
  });
  const topNavigation = document.querySelector(".site-nav");
  if (topNavigation) new ResizeObserver(([entry]) => {
    document.documentElement.style.setProperty("--nav-height", `${entry.target.getBoundingClientRect().height}px`);
  }).observe(topNavigation);
  const streamTabs = [...document.querySelectorAll(".stream-tab")];
  const industryInputs = [...document.querySelectorAll("input[data-industry]")];
  const catalogue = document.getElementById("services");
  // The page already reserves the navigation height in scroll-padding-top.
  if (controls && catalogue) new ResizeObserver(([entry]) => {
    catalogue.style.setProperty("--filters-height", `${entry.target.getBoundingClientRect().height}px`);
  }).observe(controls);
  const results = document.getElementById("catalogueResults");
  const count = document.getElementById("catalogueCount");
  const empty = document.getElementById("catalogueEmpty");
  const reset = document.querySelector("[data-reset-filters]");
  const showAll = document.getElementById("catalogueShowAll");
  const featuredIds = new Set(cases.filter(card => card.hasAttribute("data-featured")).map(card => card.id));
  let allProjects = false;
  const selectedAreas = new Set();
  const selectedIndustries = new Set();
  const tags = (card, key) => (card.dataset[key] || "").split(" ").filter(Boolean);
  const intersects = (selection, values) => !selection.size || values.some(value => selection.has(value));
  // Both filters must match the same study. Each programme counts once.
  const matchesStudy = (study, areas, industries) =>
    intersects(areas, tags(study, "categories")) && intersects(industries, tags(study, "industries"));
  const matchesProject = (card, areas, industries) => members.get(card).some(study => matchesStudy(study, areas, industries));
  const programmeSummaries = new Map(cases.filter(card => members.get(card).length > 1)
    .map(card => [card, card.querySelector("summary").cloneNode(true)]));
  const selectedStudies = new Map();
  const shownStudy = card => selectedStudies.get(card) || card;
  const resetLabel = reset?.textContent;
  const visibleCases = () => cases.filter(card => !card.hidden);

  const alignResults = () => {
    if (!results || !controls) return;
    requestAnimationFrame(() => {
      if (catalogue.classList.contains("is-featured")) {
        catalogue.scrollIntoView({ behavior: "instant", block: "start" });
        return;
      }
      const offset = (topNavigation?.getBoundingClientRect().height || 0) + controls.getBoundingClientRect().height + 24;
      window.scrollTo({ top: Math.max(0, scrollY + results.getBoundingClientRect().top - offset), behavior: "instant" });
    });
  };
  industryApply?.addEventListener("click", () => {
    writeFilters("push");
    closeIndustries();
    alignResults();
  });

  const streamRow = streamTabs[0]?.parentElement;
  let renderedAreaSelection = "";
  const revealSelectedArea = () => {
    if (!streamRow || streamRow.scrollWidth <= streamRow.clientWidth) return;
    const lastSelected = [...selectedAreas].pop();
    const tab = streamTabs.find(item => item.dataset.stream === lastSelected);
    if (!tab) return;
    const rowBounds = streamRow.getBoundingClientRect();
    const tabBounds = tab.getBoundingClientRect();
    if (tabBounds.left < rowBounds.left || tabBounds.right > rowBounds.right) {
      // Scroll only the direction selector, keeping the page and the user's focus in place.
      streamRow.scrollLeft += (tabBounds.left + tabBounds.right - rowBounds.left - rowBounds.right) / 2;
    }
  };
  if (streamRow) {
    let previousWidth = streamRow.clientWidth;
    new ResizeObserver(() => {
      if (streamRow.clientWidth === previousWidth) return;
      previousWidth = streamRow.clientWidth;
      revealSelectedArea();
    }).observe(streamRow);
  }

  const writeFilters = (mode, preserveHash = false) => {
    const url = new URL(location.href);
    url.searchParams.delete("company");
    if (allProjects) url.searchParams.set("all", "1");
    else url.searchParams.delete("all");
    for (const [key, values] of [["areas", [...selectedAreas]], ["industries", [...selectedIndustries]]]) {
      if (values.length) url.searchParams.set(key, values.join(","));
      else url.searchParams.delete(key);
    }
    if (!preserveHash) url.hash = "services";
    if (url.href !== location.href) history[mode + "State"](null, "", url);
  };

  const finalChannels = [...document.querySelectorAll(careerPage
    ? '#contact [data-placement="career_contact"]:is([data-channel="email"],[data-channel="telegram"])'
    : '.home-reading-contact-link[data-placement="final"]')];
  if (careerPage) contact?.querySelector(".contact-lead")?.insertAdjacentHTML("afterend",
    `<div class="contact-topic" hidden><strong></strong><button type="button">${english ? "Clear case" : "Убрать кейс"}</button></div>`);
  const initialDrafts = finalChannels.map(link => link.href);
  const contactTopic = contact?.querySelector(".contact-topic");
  let contactSelection = "";
  contactTopic?.querySelector("button").addEventListener("click", () => setContactTopic(""));
  function setContactTopic(topic, url, slug = "") {
    enquiryCase = slug;
    if (contactTopic) {
      contactTopic.hidden = !topic;
      contactTopic.querySelector("strong").textContent = topic;
    }
    finalChannels.forEach((link, i) => {
      const initial = new URL(initialDrafts[i]);
      if (!topic) { link.href = initial.href; return; }
      const message = initial.searchParams.get(link.dataset.channel === "email" ? "body" : "text") ||
        contact.querySelector("h2").textContent.trim();
      const subject = initial.searchParams.get("subject");
      setEnquiry(link, careerPage && subject ? subject + " – " + topic : topic, message + "\n\n" + topic + "\n" + url);
    });
  }

  const applyFilters = (mode = null, preserveHash = false) => {
    const chosen = selectedAreas.size > 0 || selectedIndustries.size > 0;
    const featured = Boolean(results) && !chosen && !allProjects;
    // The same compact toolbar serves the editorial selection and custom selections.
    catalogue?.classList.toggle("has-selection", Boolean(results));
    catalogue?.classList.toggle("is-featured", featured);
    if (results) results.hidden = false;
    if (showAll) showAll.hidden = !featured;
    if (reset) {
      reset.hidden = featured;
      reset.textContent = chosen ? resetLabel : english ? "Featured" : "Избранные";
    }
    selectedStudies.clear();
    cases.forEach(card => {
      card.hidden = !careerPage && (featured ? !featuredIds.has(card.id)
        : !matchesProject(card, selectedAreas, selectedIndustries));
      if (!careerPage) card.parentElement.hidden = card.hidden;
      if (programmeSummaries.has(card) && !card.hidden && !careerPage) {
        const match = members.get(card).find(study => matchesStudy(study, selectedAreas, selectedIndustries));
        if (match && match !== card) selectedStudies.set(card, match);
        const summary = selectedStudies.get(card)?.querySelector("summary") || programmeSummaries.get(card);
        // Keep the summary element itself: it owns keyboard focus and the click listener.
        for (const field of [".case-title", ".case-kicker", ".case-context", ".case-more-label"]) {
          const content = summary.querySelector(field);
          if (content) card.querySelector(field)?.replaceWith(content.cloneNode(true));
        }
      }
    });
    const caseCountLabel = number => {
      if (english) return number === 1 ? "project" : "projects";
      const ending = number % 10;
      const lastTwo = number % 100;
      if (ending === 1 && lastTwo !== 11) return "проект";
      if (ending >= 2 && ending <= 4 && (lastTwo < 12 || lastTwo > 14)) return "проекта";
      return "проектов";
    };
    streamTabs.forEach(tab => {
      tab.setAttribute("aria-pressed", String(selectedAreas.has(tab.dataset.stream)));
      const area = new Set([tab.dataset.stream]);
      const matches = cases.filter(card => matchesProject(card, area, selectedIndustries)).length;
      tab.querySelector(".stream-tab-count").textContent = matches;
      tab.setAttribute("aria-label", `${tab.querySelector(".stream-tab-name").textContent}, ${matches} ${caseCountLabel(matches)}`);
    });
    industryInputs.forEach(input => {
      input.checked = selectedIndustries.has(input.dataset.industry);
      const industry = new Set([input.dataset.industry]);
      const matches = cases.filter(card => matchesProject(card, selectedAreas, industry)).length;
      input.closest("label").querySelector(".industry-count").textContent = matches;
    });
    if (industryToggle) {
      const selection = industryToggle.querySelector(".industry-selected-count");
      selection.textContent = selectedIndustries.size ? String(selectedIndustries.size) : "";
    }
    const total = visibleCases().length;
    if (industryApply) {
      industryApply.textContent = chosen
        ? `${english ? "Show" : "Показать"} ${total} ${caseCountLabel(total)}`
        : english ? "Done" : "Готово";
    }
    const names = industryInputs.filter(input => input.checked).map(input => input.closest("label").querySelector("span").textContent);
    if (industryToggle) industryToggle.title = names.join(", ");
    if (finalChannels.length) {
      const areas = streamTabs.filter(tab => selectedAreas.has(tab.dataset.stream))
        .map(tab => tab.querySelector(".stream-tab-name").textContent.trim());
      const source = new URL(document.querySelector('link[rel="canonical"]').href);
      if (areas.length) source.searchParams.set("areas", [...selectedAreas].join(","));
      if (names.length) source.searchParams.set("industries", [...selectedIndustries].join(","));
      if (source.search !== contactSelection) {
        contactSelection = source.search;
        setContactTopic([...areas, ...names].join(", "), source.href + "#services");
      }
    }
    if (count) {
      if (featured) count.textContent = english ? "Featured work" : "Избранные проекты";
      else if (names.length) count.textContent = names[0] + (names.length > 1 ? " +" + (names.length - 1) : "") + "\u00a0(" + total + ")";
      else count.textContent = total + " " + caseCountLabel(total);
      count.title = names.join(", ");
    }
    if (empty) empty.hidden = total > 0;
    const areaSelection = [...selectedAreas].join(",");
    if (areaSelection !== renderedAreaSelection) {
      renderedAreaSelection = areaSelection;
      revealSelectedArea();
    }
    if (mode) {
      writeFilters(mode, preserveHash);
      if (mode === "push" && !mobileIndustriesOpen()) alignResults();
    }
  };

  const readFilters = () => {
    const url = new URL(location.href);
    selectedAreas.clear();
    selectedIndustries.clear();
    allProjects = Boolean(results) && url.searchParams.get("all") === "1";
    (url.searchParams.get("areas") || "").split(",").forEach(value => {
      if (streamTabs.some(tab => tab.dataset.stream === value)) selectedAreas.add(value);
    });
    (url.searchParams.get("industries") || "").split(",").forEach(value => {
      if (industryInputs.some(input => input.dataset.industry === value)) selectedIndustries.add(value);
    });
    if (url.hash.startsWith("#stream-")) {
      selectedAreas.clear();
      selectedIndustries.clear();
      const slug = url.hash.slice(8);
      if (streamTabs.some(tab => tab.dataset.stream === slug)) selectedAreas.add(slug);
    }
    applyFilters();
  };

  const ensureCaseVisible = card => {
    if (careerPage || !projectOf(card).hidden) return;
    selectedAreas.clear();
    selectedIndustries.clear();
    selectedAreas.add(tags(card, "categories")[0]);
    applyFilters("replace", true);
  };

  streamTabs.forEach(tab => tab.addEventListener("click", () => {
    const slug = tab.dataset.stream;
    if (selectedAreas.has(slug)) selectedAreas.delete(slug);
    else selectedAreas.add(slug);
    applyFilters("push");
    track("stream_select", { stream: [...selectedAreas].join(",") });
  }));
  industryInputs.forEach(input => input.addEventListener("change", () => {
    if (input.checked) selectedIndustries.add(input.dataset.industry);
    else selectedIndustries.delete(input.dataset.industry);
    applyFilters(mobileIndustriesOpen() ? null : "push");
    track("industry_select", { industry: [...selectedIndustries].join(",") });
  }));
  showAll?.addEventListener("click", () => {
    allProjects = true;
    applyFilters("push");
    visibleCases()[0]?.querySelector("summary")?.focus({ preventScroll: true });
  });
  reset?.addEventListener("click", () => {
    if (!selectedAreas.size && !selectedIndustries.size) allProjects = false;
    selectedAreas.clear();
    selectedIndustries.clear();
    applyFilters("push");
    (allProjects ? visibleCases()[0]?.querySelector("summary") : streamTabs[0])?.focus({ preventScroll: true });
  });
  streamHook = (slug, doScroll) => {
    if (slug === null) readFilters();
    else {
      selectedAreas.clear();
      selectedIndustries.clear();
      if (streamTabs.some(tab => tab.dataset.stream === slug)) selectedAreas.add(slug);
      applyFilters();
    }
    if (doScroll) catalogue?.scrollIntoView({ behavior: "instant", block: "start" });
  };
  const casePrefix = careerPage ? "../cases/" : "cases/";
  const caseLink = card => card.querySelector(`a[href^="${casePrefix}"]`);
  function selectEnquiry(card) {
    const link = caseLink(card);
    const slug = link?.getAttribute("href").slice(casePrefix.length).match(/^([a-z0-9-]+)\/$/)?.[1];
    if (!slug) return;
    const name = (programmeSummaries.get(card) || card).querySelector(".case-title").textContent.trim().replace(/\s+/g, " ");
    const base = document.querySelector('link[rel="canonical"]').href;
    setContactTopic(name, new URL(link.getAttribute("href"), base).href, slug);
  }
  readFilters();
  if (finalChannels.length && location.hash === "#contact") {
    // Match the translated card by its public path. Never put query text into a message.
    const slug = new URLSearchParams(location.search).get("case");
    if (slug) {
      const match = studies.find(card => caseLink(card)?.getAttribute("href") === casePrefix + slug + "/");
      if (match) selectEnquiry(match);
      const clean = new URL(location.href);
      clean.searchParams.delete("case");
      history.replaceState(history.state, "", clean);
    }
  }
  window.addEventListener("popstate", readFilters);

  const restoreCatalogue = () => {
    const visit = history.state?.catalogueReturn;
    const card = visit && studies.find(item => item.id === (visit.opener || visit.id));
    if (!card || projectOf(card).hidden) return false;
    const summary = projectOf(card).querySelector("summary");
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (location.hash !== "#services" || projectOf(card).hidden) return;
      summary.focus({ preventScroll: true });
      const top = visit.width === innerWidth && Number.isFinite(visit.top) && visit.top >= 0 && visit.top < innerHeight
        ? visit.top : controls.getBoundingClientRect().bottom + 12;
      window.scrollBy({top: summary.getBoundingClientRect().top - top, behavior: "instant"});
    }));
    return true;
  };
  if (results && location.hash === "#services" && document.referrer) {
    const referrer = new URL(document.referrer);
    try {
      const visit = JSON.parse(sessionStorage.getItem(visitKey));
      const card = studies.find(item => item.id === visit?.id);
      const article = card?.querySelector('a[href^="cases/"]');
      if (article && referrer.origin === location.origin && referrer.pathname === visit.article &&
          referrer.pathname === new URL(article.href).pathname) {
        history.replaceState({ catalogueReturn: visit }, "");
        sessionStorage.removeItem(visitKey);
      }
    } catch (_) { /* A regular #services link still works. */ }
  }

  const modal = document.getElementById("caseModal");

  if (modal && cases.length) {
    const inner = modal.querySelector(".case-modal-inner");
    const slots = {
      stream: modal.querySelector(".case-modal-stream"),
      kicker: modal.querySelector(".case-modal-kicker"),
      title: modal.querySelector(".case-modal-title"),
      context: modal.querySelector(".case-modal-context"),
      claims: modal.querySelector(".case-modal-claims"),
      facts: modal.querySelector(".case-modal-facts")
    };
    const prevButton = modal.querySelector("[data-case-nav='prev']");
    const nextButton = modal.querySelector("[data-case-nav='next']");
    let opener = null;
    let openerY = 0;
    let fromHistory = false;
    let current = null;
    let returnUrl = window.location.pathname + window.location.search;

    const streamOf = (card) => tags(card, "categories")[0] || "";
    let caseSequence = [];
    const labelOf = (slug) => document.querySelector(`.stream-tab[data-stream="${slug}"] .stream-tab-name`)?.textContent.trim() || ({
      strategy: english ? "Growth strategy" : "Стратегия роста",
      transformation: english ? "Transformation" : "Трансформация",
      efficiency: english ? "Operations" : "Эффективность",
      deals: english ? "Deals & investment" : "Сделки и\u00a0инвестиции"
    }[slug] || "");

    const enquiryTopic = modal.querySelector(".case-enquiry-topic");
    const share = modal.querySelector(".case-modal-share");
    const shareStatus = document.getElementById("shareStatus");
    const shareLabel = share?.textContent;
    let shareTimer, shareRequest = 0;
    function resetShare() {
      ++shareRequest;
      clearTimeout(shareTimer);
      if (share) share.textContent = shareLabel;
      if (shareStatus) shareStatus.textContent = "";
    }
    const fill = (card, addHistoryEntry, parent) => {
      resetShare();
      current = card;
      const slug = streamOf(card);
      const activeArea = tags(card, "categories").find(category => selectedAreas.has(category));
      slots.stream.textContent = labelOf(activeArea || slug);
      const summary = programmeSummaries.get(card) || card.querySelector("summary");
      slots.kicker.replaceChildren(...[...(summary.querySelector(".case-kicker")?.childNodes || [])].map(node => node.cloneNode(true)));
      slots.title.replaceChildren(...[...(summary.querySelector(".case-title")?.childNodes || [])].map(node => node.cloneNode(true)));
      const casePath = card.querySelector('a[href^="cases/"]')?.getAttribute("href");
      const base = document.querySelector('link[rel="canonical"]')?.href;
      const reference = base && /^cases\/[a-z0-9-]+\/$/.test(casePath)
        ? new URL(casePath, base).href : "";
      const title = slots.title.textContent.trim().replace(/\s+/g, " ");
      if (enquiryTopic) enquiryTopic.textContent = title;
      if (title && reference) setContactTopic(title, reference, casePath.split("/")[1]);
      modal.querySelectorAll("[data-draft]").forEach(link => {
        if (link.dataset.draft === "consultation") {
          const recipient = finalChannels.find(item => item.dataset.channel === link.dataset.channel);
          const intro = link.parentElement.dataset.intro;
          if (recipient && intro && title && reference) {
            setEnquiry(link, title, decodeURIComponent(intro) + "\n\n" + title + "\n" + reference, recipient.href);
          } else link.href = "#contact";
          return;
        }
        if (link.dataset.draft === "mentoring") {
          link.href = "services/mentoring/" + (reference ? "?case=" + casePath.split("/")[1] : "");
        }
      });
      slots.context.textContent = "";
      slots.context.hidden = true;
      const claims = card.querySelector(".claim-stack");
      slots.claims.innerHTML = claims ? claims.innerHTML : "";
      slots.claims.hidden = !claims;
      const facts = card.querySelector(".project-facts");
      slots.facts.innerHTML = facts ? facts.innerHTML : "";
      const outcome = slots.facts.querySelector(".fact--result");
      if (outcome) {
        const permalink = outcome.querySelector(".case-permalink");
        if (permalink) {
          const text = document.createElement("span");
          text.append(...[...permalink.parentNode.childNodes].filter(node => node !== permalink));
          permalink.before(text);
          const detailLink = permalink.querySelector("a[data-question]");
          if (detailLink) {
            const question = document.createElement("span");
            question.className = "case-preview-question";
            question.textContent = detailLink.dataset.question;
            permalink.prepend(question);
          }
        }
        slots.facts.prepend(outcome);
        const example = slots.facts.querySelector(".pnl-case-example, .case-preview");
        if (example) outcome.after(example);
        const programme = slots.facts.querySelector(".case-relations");
        if (programme && !card.dataset.parentCase) outcome.after(programme);
      }
      slots.facts.classList.toggle("project-facts--star", Boolean(facts?.classList.contains("project-facts--star")));
      slots.facts.querySelectorAll("[id]").forEach((node) => {
        const old = node.id;
        node.id = `m-${old}`;
        slots.facts.querySelectorAll(`[aria-describedby="${old}"]`)
          .forEach((ref) => ref.setAttribute("aria-describedby", `m-${old}`));
      });
      const index = caseSequence.indexOf(card);
      prevButton.disabled = index <= 0;
      nextButton.disabled = index < 0 || index >= caseSequence.length - 1;
      if (inner) inner.scrollTop = 0;
      try {
        if (window.location.hash !== `#${card.id}`) {
          if (addHistoryEntry) {
            const depth = parent ? (history.state?.caseDepth || 0) + 1 : 1;
            history.pushState({ portfolioCase: true, caseDepth: depth, parent, opener: opener?.closest(".case-card")?.id, openerY }, "", `#${card.id}`);
          } else history.replaceState({ ...history.state, innerTop: 0, parent: null }, "", `#${card.id}`);
        }
      } catch (_) {
        // Адресная строка не критична для работы окна
      }
    };

    const openCase = (card, scrollToStream = false, trigger = null) => {
      if (modal.open && current === card) return;
      const slug = streamOf(card);
      const fresh = !modal.open;
      const restoring = location.hash === `#${card.id}`;
      const drill = !fresh && !restoring && card.dataset.parentCase === current.id;
      if (!fresh && !restoring && history.state?.parent === card.id) {
        history.back();
        return;
      }
      if (drill) history.replaceState({ ...history.state, innerTop: inner.scrollTop }, "");
      if (fresh) {
        if (!trigger) ensureCaseVisible(card);
        if (!careerPage) writeFilters("replace", true);
      }
      const programme = projectOf(card);
      caseSequence = (programme.hidden ? cases : visibleCases()).map(shownStudy);
      const index = caseSequence.findIndex(item => projectOf(item) === programme);
      if (card.dataset.parentCase && (drill || shownStudy(programme) !== card)) {
        caseSequence.splice(index, 1, programme, card);
      } else caseSequence[index] = card;
      if (scrollToStream) {
        document.getElementById("services")?.scrollIntoView({ behavior: "instant", block: "start" });
      }
      if (!modal.open) {
        fromHistory = !trigger && Boolean(history.state?.portfolioCase);
        opener = trigger || (fromHistory && studies.find(item => item.id === history.state.opener)?.querySelector("summary")) || null;
        openerY = trigger?.getBoundingClientRect().top ?? history.state?.openerY ?? 0;
        const homeSection = opener?.closest("section[id]")?.id;
        const returnHash = careerPage ? window.location.hash
          : homeSection ? `#${homeSection}` : "#services";
        returnUrl = window.location.pathname + window.location.search + returnHash;
        if (careerPage && returnHash.startsWith("#case-")) {
          returnUrl = window.location.pathname + window.location.search + "#projects";
        }
        modal.showModal();
      }
      const wasOpen = !fresh;
      fill(card, fresh || drill, drill ? current.id : null);
      track("case_open", { case: card.id, stream: slug });
      if (wasOpen) {
        slots.title.tabIndex = -1;
        slots.title.focus({ preventScroll: true });
      } else {
        modal.querySelector(".case-modal-close")?.focus();
      }
      if (restoring && history.state?.innerTop) inner.scrollTop = history.state.innerTop;
    };
    caseHook = openCase;
    // Прямые ссылки раскрывают ту же краткую карточку на текущей странице.
    if (location.hash.startsWith("#case-")) openHashTarget(false);

    document.querySelectorAll("a[href^='#case-']").forEach((link) => {
      link.addEventListener("click", (event) => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const target = document.getElementById(link.getAttribute("href").slice(1));
        const card = target?.dataset.caseTarget ? document.getElementById(target.dataset.caseTarget) : target;
        if (!card?.classList.contains("case-card")) return;
        event.preventDefault();
        openCase(card, false, link);
      });
    });

    // Persist only a known project and its card position. No return URL is accepted.
    modal.addEventListener("click", event => {
      const link = event.target.closest('a[href^="cases/"], a.hr-preview');
      if (!link || !current || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.classList.contains("hr-preview")) {
        history.replaceState({ ...history.state, innerTop: inner.scrollTop }, "");
        return;
      }
      if (!results) return;
      const article = new URL(link.href);
      // A project example may belong to another case. Return to the card that opened it.
      const target = article.hash === "#project" ? studies.find(card => caseLink(card)?.pathname === article.pathname) : current;
      if (article.origin !== location.origin || !/^cases\/[a-z0-9-]+\/(?:#project)?$/.test(link.getAttribute("href")) ||
          !target || caseLink(target)?.pathname !== article.pathname) return;
      const anchor = projectOf(current).querySelector("summary");
      const top = anchor === opener ? openerY : null;
      history.replaceState({ ...history.state, innerTop: inner.scrollTop }, "");
      try {
        sessionStorage.setItem(visitKey, JSON.stringify({ id: target.id, opener: current.id, article: article.pathname, top, width: innerWidth }));
      } catch (_) { /* Direct links also work in private sessions. */ }
    });

    // Related case links are cloned into the dialog with the case content.
    modal.addEventListener("click", (event) => {
      const link = event.target.closest("a[href^='#case-']");
      if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const target = document.getElementById(link.getAttribute("href").slice(1));
      const card = target?.dataset.caseTarget ? document.getElementById(target.dataset.caseTarget) : target;
      if (!card?.classList.contains("case-card")) return;
      event.preventDefault();
      openCase(card);
    });

    cases.forEach((card) => {
      const summary = card.querySelector("summary");
      summary?.addEventListener("click", (event) => {
        if (event.target.closest("a[href]")) return;
        event.preventDefault();
        openCase(shownStudy(card), false, summary);
      });
    });

    const step = (delta) => {
      if (!current) return;
      const index = caseSequence.indexOf(current);
      if (index < 0) return;
      const next = caseSequence[index + delta];
      if (next) openCase(next);
    };
    prevButton?.addEventListener("click", () => step(-1));
    nextButton?.addEventListener("click", () => step(1));

    share?.addEventListener("click", async () => {
      resetShare();
      const request = shareRequest;
      const page = current?.querySelector('a[href^="cases/"], a[href^="../cases/"]');
      let message;
      try {
        await navigator.clipboard.writeText(page?.href || window.location.href);
        message = english ? "Link copied" : "Ссылка скопирована";
      } catch {
        message = english ? "Copy the address from your browser" : "Скопируйте адрес из\u00a0строки браузера";
      }
      if (request !== shareRequest) return;
      clearTimeout(shareTimer);
      share.textContent = message;
      if (shareStatus) shareStatus.textContent = message;
      shareTimer = window.setTimeout(resetShare, 1800);
    });

    modal.addEventListener("keydown", (event) => {
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      if (event.target.closest("a[href],button:not([disabled]):not(.case-modal-close)") || event.altKey || event.metaKey || event.ctrlKey) return;
      event.preventDefault();
      step(event.key === "ArrowLeft" ? -1 : 1);
    });
    const closeCase = (preserveCaseUrl = false) => {
      if (!modal.open) return;
      try {
        if (!preserveCaseUrl && current && window.location.hash === `#${current.id}`) {
          if (history.state?.portfolioCase) {
            history.go(-(history.state.caseDepth || 1));
            return;
          }
          history.replaceState(null, "", returnUrl);
        }
      } catch (_) {
        // Адресная строка не критична для работы окна
      }
      const restore = opener?.getClientRects().length;
      const focusTarget = restore ? opener : careerPage
        ? document.querySelector(`a[href="#${current.id}"]`) || document.querySelector(".career-all-projects")
        : !projectOf(current).hidden ? projectOf(current).querySelector("summary") : streamTabs[0];
      resetShare();
      modal.close();
      opener = null;
      current = null;
      if (preserveCaseUrl) return;
      // Fragment navigation may reposition the catalogue after popstate.
      requestAnimationFrame(() => {
        if (modal.open || !focusTarget?.isConnected) return;
        focusTarget.focus({ preventScroll: true });
        if (restore) window.scrollBy({ top: focusTarget.getBoundingClientRect().top - openerY, behavior: "instant" });
        else if (!fromHistory) focusTarget.scrollIntoView({ block: "center", behavior: "instant" });
      });
    };
    modal.addEventListener("cancel", event => {
      event.preventDefault();
      closeCase();
    });
    modal.querySelector(".case-modal-foot")?.addEventListener("click", event => {
      if (!event.target.closest('.case-modal-contact[href="#contact"]')) return;
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (!contact) return;
      event.preventDefault();
      if (careerPage && current) selectEnquiry(current);
      closeCase(true);
      location.hash = "contact";
      const contactHeading = contact.querySelector("h2");
      if (contactHeading) {
        contactHeading.tabIndex = -1;
        contactHeading.focus({ preventScroll: true });
      }
      contact.scrollIntoView({ block: "start", behavior: "instant" });
    });
    modal.querySelector(".case-modal-close")?.addEventListener("click", () => closeCase());
    modal.addEventListener("click", (event) => {
      if (event.target === modal) closeCase();
    });
    // WebKit can reset focus after pageshow when the document is restored from cache.
    window.addEventListener("pageshow", () => requestAnimationFrame(() => {
      if (modal.open && !modal.contains(document.activeElement)) {
        modal.querySelector(".case-modal-close")?.focus({ preventScroll: true });
      }
    }));
    window.addEventListener("popstate", () => {
      if (modal.open && !studies.some((card) => window.location.hash === `#${card.id}`)) closeCase();
    });

  }

  document.querySelectorAll(".faq details").forEach((item, index) => {
    item.addEventListener("toggle", () => {
      if (item.open) track("faq_open", { item: index + 1 });
    });
  });
})();
