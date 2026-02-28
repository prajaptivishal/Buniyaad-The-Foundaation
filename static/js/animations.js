document.addEventListener("DOMContentLoaded", function () {
  var loader = document.getElementById("page-loader");
  if (loader) {
    // Show loader only on first page load, not on every navigation
    if (!window.sessionStorage.getItem("buniyaadFirstLoadDone")) {
      window.sessionStorage.setItem("buniyaadFirstLoadDone", "1");
      loader.classList.add("hidden");
      setTimeout(function () {
        if (loader.parentNode) {
          loader.parentNode.removeChild(loader);
        }
      }, 400);
    } else {
      // Remove instantly on subsequent pages to avoid icon flash/zoom
      if (loader.parentNode) {
        loader.parentNode.removeChild(loader);
      }
    }
  }

  var main = document.querySelector("main");
  if (!main) return;

  var selectors = [
    "section",
    ".banner-bottom .ban-grid",
    ".photo-item",
    ".facility-card",
    ".feature-item",
    ".faculty-card",
    ".course-section",
    ".testimonial-container",
    ".contact-info-card",
    ".contact-form-container"
  ];

  var elements = [];
  selectors.forEach(function (sel) {
    main.querySelectorAll(sel).forEach(function (el) {
      elements.push(el);
    });
  });

  elements.forEach(function (el, index) {
    el.classList.add("reveal");
    // Staggered delay for smoother animation
    el.style.transitionDelay = (index * 80) + "ms";
  });

  if (!("IntersectionObserver" in window)) {
    elements.forEach(function (el) {
      el.classList.add("reveal-visible");
    });
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add("reveal-visible");
        observer.unobserve(entry.target);
      }
    });
  }, {
    threshold: 0.1
  });

  elements.forEach(function (el) {
    observer.observe(el);
  });
});
