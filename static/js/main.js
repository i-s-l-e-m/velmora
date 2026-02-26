// ===== Real-time Unread Messages Badge =====
(function() {
    let lastCount = -1;
    let pollTimer = null;

    function updateBadge(count) {
        const badges = document.querySelectorAll('.nav-badge');
        if (count > 0) {
            const label = count > 99 ? '99+' : count;
            if (badges.length > 0) {
                badges.forEach(b => { b.textContent = label; b.style.display = 'flex'; });
            } else {
                document.querySelectorAll('.nav-msg-wrap').forEach(wrap => {
                    const badge = document.createElement('span');
                    badge.className = 'nav-badge';
                    badge.textContent = label;
                    wrap.appendChild(badge);
                });
            }
        } else {
            badges.forEach(b => b.remove());
        }
    }

    function checkUnread(force) {
        if (force) lastCount = -1; // إعادة تعيين لإجبار التحديث
        fetch('/api/unread-count', { credentials: 'same-origin' })
            .then(r => r.json())
            .then(data => {
                if (!data.logged_in) { stopPolling(); return; }
                if (data.count !== lastCount) {
                    lastCount = data.count;
                    updateBadge(data.count);
                }
            })
            .catch(() => {});
    }

    function startPolling(force) {
        stopPolling();
        checkUnread(force);
        pollTimer = setInterval(() => checkUnread(false), 8000);
    }

    function stopPolling() {
        if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
    }

    document.addEventListener('DOMContentLoaded', function() {
        if (document.querySelector('.nav-msg-wrap')) {
            startPolling(true);
        }
    });

    // عند العودة للصفحة — تحديث فوري (يحل مشكلة بقاء الأشعار بعد القراءة)
    document.addEventListener('visibilitychange', function() {
        if (!document.querySelector('.nav-msg-wrap')) return;
        if (document.hidden) {
            stopPolling();
        } else {
            startPolling(true); // force refresh عند العودة
        }
    });

    // Back/Forward cache
    window.addEventListener('pageshow', function() {
        if (document.querySelector('.nav-msg-wrap')) {
            startPolling(true);
        }
    });
})();
