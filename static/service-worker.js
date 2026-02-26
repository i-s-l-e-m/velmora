// Service Worker للتطبيق
const CACHE_NAME = 'marketplace-v1';
const urlsToCache = [
  '/',
  '/static/css/style.css',
  '/static/js/main.js',
  '/static/images/no-image.png',
  '/static/manifest.json'
];

// التثبيت
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => {
        console.log('✅ تم فتح الـ cache');
        return cache.addAll(urlsToCache);
      })
  );
});

// التفعيل
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheName !== CACHE_NAME) {
            console.log('🗑️ حذف cache قديم:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});

// جلب البيانات
self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => {
        // إذا وجد في الـ cache
        if (response) {
          return response;
        }
        
        // إذا لم يوجد، جلبه من الإنترنت
        return fetch(event.request).then(response => {
          // تخزين الملفات الجديدة
          if (!response || response.status !== 200 || response.type !== 'basic') {
            return response;
          }
          
          const responseToCache = response.clone();
          caches.open(CACHE_NAME)
            .then(cache => {
              cache.put(event.request, responseToCache);
            });
          
          return response;
        });
      })
  );
});
