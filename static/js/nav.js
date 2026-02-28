function toggleMenu() {
  var navbar = document.querySelector(".navbar");
  if (navbar) {
    navbar.classList.toggle("active");
  }
}

document.addEventListener("DOMContentLoaded", function () {
  var links = document.querySelectorAll(".nav-links a");
  var currentPath = window.location.pathname.toLowerCase();

  links.forEach(function (link) {
    var href = link.getAttribute("href") || "";
    var url = new URL(href, window.location.origin);
    var linkPath = url.pathname.toLowerCase();
    var linkPage = linkPath.replace(/\/+$/, "").split("/").pop() || "home";
    var currentPage = currentPath.replace(/\/+$/, "").split("/").pop() || "home";

    if (currentPage === linkPage) {
      link.classList.add("active");
    }
    if (currentPage === "home" && linkPage === "") {
      link.classList.add("active");
    }
  });
});

