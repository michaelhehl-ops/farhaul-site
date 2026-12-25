(function () {
  'use strict';

  var APP_STORE_HOST = 'apps.apple.com';

  function closestAnchor(node) {
    if (!node) return null;
    if (node.nodeType === 3) node = node.parentNode;
    if (!node) return null;
    if (typeof node.closest === 'function') return node.closest('a');
    while (node && node !== document) {
      if (node.tagName === 'A') return node;
      node = node.parentNode;
    }
    return null;
  }

  function isAppStoreLink(anchor) {
    if (!anchor || !anchor.href) return false;
    try {
      var url = new URL(anchor.href, window.location.href);
      var host = url.hostname.toLowerCase();
      return host === APP_STORE_HOST || host.slice(-APP_STORE_HOST.length - 1) === '.' + APP_STORE_HOST;
    } catch (err) {
      return false;
    }
  }

  function buttonLocation(anchor) {
    if (anchor.closest) {
      if (anchor.closest('.site-header')) return 'header';
      if (anchor.classList.contains('store-badge--hero') || anchor.closest('.hero, .landing-hero')) return 'hero';
      if (anchor.classList.contains('store-badge--close') || anchor.closest('.download-band')) return 'close';
    } else {
      if (anchor.classList.contains('store-badge--hero')) return 'hero';
      if (anchor.classList.contains('store-badge--close')) return 'close';
      if (anchor.classList.contains('store-badge')) return 'header';
    }
    if (!anchor.classList.contains('store-badge')) return 'inline';
    return 'other';
  }

  function trackAppStoreClick(anchor) {
    if (typeof window.gtag !== 'function') return;
    try {
      window.gtag('event', 'app_store_click', {
        button_location: buttonLocation(anchor),
        link_url: anchor.href,
        transport_type: 'beacon'
      });
    } catch (err) {
      // Analytics may be blocked or unavailable; never interrupt navigation.
    }
  }

  function onAppStoreClick(event) {
    var anchor = closestAnchor(event.target);
    if (!isAppStoreLink(anchor)) return;
    trackAppStoreClick(anchor);
  }

  document.addEventListener('click', onAppStoreClick, true);
})();
