self.options = {
    "domain": "3nbf4.com",
    "zoneId": 12441305
}
self.lary = ""
try { importScripts('https://3nbf4.com/act/files/service-worker.min.js?r=sw'); } catch (e) { /* own push below must still register */ }

/* Our News own news notifications (27 Dec 2026). Only handles payloads sent
   by the Our News send-push function ({title, body, url, image}); anything
   else is left to the Monetag handler above. */
self.addEventListener('push', function (event) {
  var data = null;
  try { data = event.data ? event.data.json() : null; } catch (e) { data = null; }
  if (!data || !data.title || !data.body) return;
  var url = (typeof data.url === 'string' && (data.url.charAt(0) === '/' || data.url.indexOf('https://ournews.pages.dev/') === 0)) ? data.url : '/';
  var image = (typeof data.image === 'string' && /^https:\/\//.test(data.image)) ? data.image : '';
  var opts = {
    body: data.body,
    icon: 'https://gtaqnajuueosfgqpanoh.supabase.co/storage/v1/object/public/brand/our-news-logo.png',
    badge: 'https://gtaqnajuueosfgqpanoh.supabase.co/storage/v1/object/public/brand/our-news-logo.png',
    data: { url: url },
    tag: 'ournews-news'
  };
  if (image) opts.image = image;
  event.waitUntil(self.registration.showNotification(data.title, opts));
});
self.addEventListener('notificationclick', function (event) {
  var url = event.notification && event.notification.data && event.notification.data.url;
  if (!url) return;
  event.notification.close();
  event.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].url.indexOf('https://ournews.pages.dev') === 0 && 'focus' in list[i]) {
        list[i].navigate(url);
        return list[i].focus();
      }
    }
    return clients.openWindow(url);
  }));
});
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(clients.claim()); });
