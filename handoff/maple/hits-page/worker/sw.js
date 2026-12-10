// Service worker for the alert-hits page (scope = the link-token folder). Shows each pushed alert and opens the page at its card.
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = { title: 'New alert', body: e.data ? e.data.text() : '' }; }
  const t = Date.now();
  e.waitUntil((async () => {
    await self.registration.showNotification(d.title || 'New alert', {
      body: d.body || '', tag: d.id || 'alert', renotify: true, requireInteraction: !!d.sticky, icon: 'icon-192.png', badge: 'icon-192.png',
      data: { id: d.id || null, url: d.url || './' }, timestamp: d.at ? d.at * 1000 : t });
    for (const c of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) c.postMessage({ type: 'push', id: d.id, t, title: d.title });
  })());
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const d = e.notification.data || {}, target = new URL(d.url || './', self.registration.scope).href;
  e.waitUntil((async () => {
    const cs = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const c of cs) { if (c.url.startsWith(self.registration.scope)) { await c.focus(); c.postMessage({ type: 'open', id: d.id }); return; } }
    await self.clients.openWindow(target);
  })());
});
