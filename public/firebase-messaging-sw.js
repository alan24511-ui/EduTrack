/* FCM replaces these public values during build; no private key belongs here. */

// Install this before Firebase Messaging: its own listener otherwise handles clicks.
self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  event.stopImmediatePropagation();

  const requestedUrl = event.notification.data?.url
    || event.notification.data?.FCM_MSG?.data?.url
    || '';
  let targetUrl = requestedUrl ? new URL(requestedUrl, self.location.origin) : null;
  if (targetUrl && targetUrl.origin !== self.location.origin) {
    targetUrl = new URL('/', self.location.origin);
  }

  event.waitUntil((async () => {
    const clients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const client of clients) {
      if ('focus' in client) {
        if (targetUrl && client.url !== targetUrl.href && 'navigate' in client) {
          await client.navigate(targetUrl.href);
        }
        return client.focus();
      }
    }
    return self.clients.openWindow(targetUrl?.href || `${self.location.origin}/`);
  })());
});

importScripts('/runtime-config.js');
importScripts('https://www.gstatic.com/firebasejs/11.10.0/firebase-app-compat.js');
importScripts('https://www.gstatic.com/firebasejs/11.10.0/firebase-messaging-compat.js');

const config = self.__EDUTRACK_CONFIG__?.firebase;
if (config?.apiKey && config?.projectId && config?.messagingSenderId && config?.appId) {
  const firebaseApp = firebase.apps.length
    ? firebase.app()
    : firebase.initializeApp(config);
  const messaging = firebase.messaging(firebaseApp);

  messaging.onBackgroundMessage((payload) => {
    // FCM displays notification payloads itself. Showing one here would duplicate it.
    if (payload.notification) return;

    const title = payload.data?.title || 'EduTrack';
    const options = {
      body: payload.data?.body || 'Tienes una nueva notificación.',
      data: { url: payload.data?.url || '/' },
      tag: payload.data?.eventoId || undefined,
      renotify: false,
    };
    return self.registration.showNotification(title, options);
  });
}
