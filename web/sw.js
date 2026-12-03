// Service worker מינימלי - נדרש כדי שהדפדפן יציע להתקין את האפליקציה.
// הוא לא מתערב בשום בקשה ולא שומר כלום במטמון: הכל נטען מהרשת כרגיל.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
