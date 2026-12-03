// Service worker של m.chimovich rain radar
// 1. נדרש כדי שהדפדפן יציע להתקין את האפליקציה.
// 2. כשפותחים את האפליקציה מהסמל, הדף נטען תמיד מהרשת ולא מהזיכרון של הטלפון.
//    כך נפתחת מיד הגרסה העדכנית, בלי טעינה כפולה (שגרמה להשהייה בהופעת העננים).
// הוא לא שומר שום דבר במטמון: המכ"ם, העננים והמפות נטענים מהרשת כרגיל.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;               // רק טעינת הדף עצמו
  e.respondWith(
    fetch(e.request, {cache: 'no-store'}).catch(() => fetch(e.request))
  );
});
