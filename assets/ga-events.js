/*
  App Store click events for the site Google Analytics 4 tag.

  The gtag loader and config live in each HTML page. This file only listens.
  It does not call gtag('config') and does not send another pageview.

  On a[data-analytics-event="app_store_click"] it sends:
    gtag('event', 'app_store_click', { link_context, transport_type: 'beacon' })

  link_context is data-analytics-context, and only when that value is a short
  page/link slug (letters, digits, underscores). The destination URL, link
  title, query string, and anything typed into a tool are not read or sent.
*/
(function () {
  "use strict";

  var CONTEXT = /^[a-z0-9_]{1,80}$/;

  document.addEventListener("click", function (event) {
    var node = event.target;
    if (!node) return;
    if (typeof node.closest !== "function") {
      node = node.parentElement;
      if (!node || typeof node.closest !== "function") return;
    }
    var link = node.closest('a[data-analytics-event="app_store_click"]');
    if (!link || typeof window.gtag !== "function") return;

    var params = { transport_type: "beacon" };
    var context = link.getAttribute("data-analytics-context") || "";
    if (CONTEXT.test(context)) params.link_context = context;
    window.gtag("event", "app_store_click", params);
  }, true);
}());
