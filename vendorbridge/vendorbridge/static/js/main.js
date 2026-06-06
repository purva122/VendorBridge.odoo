// VendorBridge - Main JS (optional enhancements)
console.log('%c[VendorBridge] ERP initialized successfully', 'color:#6D28D9');

// Example: Auto-refresh dashboard stats every 30s (if on dashboard)
if (window.location.pathname === '/dashboard') {
    setInterval(() => {
        fetch('/api/stats')
            .then(res => res.json())
            .then(data => {
                // Could update cards dynamically here
                console.log('[VendorBridge] Live stats updated', data);
            })
            .catch(() => {});
    }, 30000);
}

// Keyboard shortcut for new RFQ (P key)
document.addEventListener('keydown', function(e) {
    if (e.key.toLowerCase() === 'p' && document.activeElement.tagName === 'BODY') {
        const createBtn = document.querySelector('a[href*="create_rfq"]');
        if (createBtn) {
            e.preventDefault();
            createBtn.click();
        }
    }
});
