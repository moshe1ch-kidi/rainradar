// Service worker מינימלי - נדרש כדי שהדפדפן יציע להתקין את האפליקציה.
// הוא לא שומר כלום במטמון: כל הבקשות עוברות לרשת כרגיל, כך שהמכ"ם תמיד עדכני.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
