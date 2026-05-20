// Local jsQR stub.
// To use a local copy of jsQR, replace this file's contents with the jsQR library
// (https://github.com/cozmo/jsQR). If you prefer, download the minified file and
// save it here as `static/js/jsqr.js`.
//
// For now, this stub will attempt to load the library from jsDelivr dynamically
// if it's not already present.
(function(){
  if (typeof window.jsQR !== 'undefined') return;
  var s = document.createElement('script');
  s.src = 'https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js';
  s.async = false;
  s.onload = function(){ console.log('jsQR loaded from CDN (fallback)'); };
  s.onerror = function(){ console.warn('Failed to load jsQR from CDN; please add local jsQR to static/js/jsqr.js'); };
  document.head.appendChild(s);
})();
