/**
 * Custom modifications for World of Slaves website
 * - Disable download button
 * - Disable login button
 * - Replace video URLs to local paths
 * - Add custom page handling for nft200
 */

(function() {
    const WOS_BASE = (window.__WOS_BASE__ || '').replace(/\/+$/, '');
    const withBase = (p) => `${WOS_BASE}${p}`;

    // Configuration
    const config = {
        disableDownload: true,
        disableDownloadSelector: 'a[href*="files.worldofslaves.io"], a[href*="download"], button:contains("下載")',
        disableLogin: true,
        disableLoginSelector: 'button:contains("登入"), a:contains("登入")',
        replaceVideoUrls: true,
        buttonDisabledClass: 'disabled-btn',
        // Video URL mappings
        videoMappings: {
            'https://worldofslaves.io/comp15.mp4': withBase('/home/comp15_h264.m3u8'),
            'https://worldofslaves.io/comp16.mp4': withBase('/home/comp16_h264.m3u8'),
            'https://worldofslaves.io/comp15.m3u8': withBase('/home/comp15.m3u8'),
            'https://worldofslaves.io/comp16.m3u8': withBase('/home/comp16.m3u8'),
            'https://worldofslaves.io/comp15_h264.m3u8': withBase('/home/comp15_h264.m3u8'),
            'https://worldofslaves.io/comp16_h264.m3u8': withBase('/home/comp16_h264.m3u8'),
            'https://video.worldofslaves.io/comp15.mp4': withBase('/home/comp15_h264.m3u8'),
            'https://video.worldofslaves.io/comp16.mp4': withBase('/home/comp16_h264.m3u8'),
            'https://video.worldofslaves.io/comp15.m3u8': withBase('/home/comp15.m3u8'),
            'https://video.worldofslaves.io/comp16.m3u8': withBase('/home/comp16.m3u8'),
            'https://video.worldofslaves.io/comp15_h264.m3u8': withBase('/home/comp15_h264.m3u8'),
            'https://video.worldofslaves.io/comp16_h264.m3u8': withBase('/home/comp16_h264.m3u8')
        }
    };

    function getMock401Body(url) {
        if (typeof url !== 'string') return null;
        let pathname = url;
        try {
            pathname = new URL(url, window.location.origin).pathname;
        } catch (_) {}
        if (WOS_BASE && pathname.startsWith(WOS_BASE + '/')) {
            pathname = pathname.slice(WOS_BASE.length);
        }
        const normalized = pathname.replace(/\/+$/, '');
        if (normalized === '/api/auth/me' || normalized === '/api/me/avatars') {
            return JSON.stringify({ detail: 'Missing access token' });
        }
        if (normalized === '/api/auth/refresh') {
            return JSON.stringify({ detail: 'No refresh token.' });
        }
        return null;
    }

    // Helper function to replace URL if it matches our mappings
    function replaceUrlIfFound(url) {
        if (typeof url !== 'string') return url;
        if (WOS_BASE && url === '/api/settings.json') {
            return withBase('/api/settings.json');
        }
        for (const [oldUrl, newUrl] of Object.entries(config.videoMappings)) {
            if (url === newUrl) return url;
            const filename = oldUrl.replace('https://worldofslaves.io/', '').replace('https://video.worldofslaves.io/', '');
            if (url.includes(oldUrl) || (url.includes(filename) && !(WOS_BASE && url.startsWith(WOS_BASE + '/')))) {
                return newUrl;
            }
        }
        return url;
    }

    // Intercept XMLHttpRequest to mock 401 auth APIs and replace video URLs
    const originalOpen = XMLHttpRequest.prototype.open;
    const originalSend = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.open = function(method, url, ...args) {
        this._wosMock401 = getMock401Body(url);
        const newUrl = replaceUrlIfFound(url);
        if (newUrl !== url) {
            console.log('[WOS Custom] XMLHttpRequest URL replaced:', url, '->', newUrl);
        }
        return originalOpen.apply(this, [method, newUrl, ...args]);
    };
    XMLHttpRequest.prototype.send = function(...args) {
        if (this._wosMock401) {
            const body = this._wosMock401;
            setTimeout(() => {
                Object.defineProperty(this, 'readyState', { configurable: true, value: 4 });
                Object.defineProperty(this, 'status', { configurable: true, value: 401 });
                Object.defineProperty(this, 'statusText', { configurable: true, value: 'Unauthorized' });
                Object.defineProperty(this, 'responseText', { configurable: true, value: body });
                Object.defineProperty(this, 'response', { configurable: true, value: body });
                if (typeof this.onreadystatechange === 'function') this.onreadystatechange();
                this.dispatchEvent(new Event('readystatechange'));
                if (typeof this.onload === 'function') this.onload();
                this.dispatchEvent(new Event('load'));
                if (typeof this.onloadend === 'function') this.onloadend();
                this.dispatchEvent(new Event('loadend'));
            }, 0);
            return;
        }
        return originalSend.apply(this, args);
    };

    // Intercept Fetch API to mock 401 auth APIs and replace video URLs
    const originalFetch = window.fetch;
    window.fetch = function(url, init) {
        const reqUrl = typeof url === 'string' ? url : (url && url.url);
        const mock401 = getMock401Body(reqUrl);
        if (mock401) {
            return Promise.resolve(new Response(mock401, {
                status: 401,
                statusText: 'Unauthorized',
                headers: { 'Content-Type': 'application/json; charset=utf-8' }
            }));
        }
        const newUrl = typeof url === 'string' ? replaceUrlIfFound(url) : url;
        if (typeof url === 'string' && newUrl !== url) {
            console.log('[WOS Custom] Fetch URL replaced:', url, '->', newUrl);
        }
        return originalFetch(newUrl, init);
    };

    // Function to disable download button
    function disableDownloadButton() {
        // Method 1: Find links with download URLs
        const downloadLinks = document.querySelectorAll('a[href*="files.worldofslaves.io"]');
        downloadLinks.forEach(link => {
            disableElement(link);
        });

        // Method 2: Find elements with "下載" text
        const allElements = document.querySelectorAll('a, button, [role="button"]');
        allElements.forEach(el => {
            if (el.textContent && el.textContent.trim() === '下載') {
                disableElement(el);
            }
        });

        // Method 3: Monitor for dynamically added elements
        observeForDownloadButtons();
    }

    // Function to disable login button
    function disableLoginButton() {
        // Method 1: Find elements with "登入" text
        const allElements = document.querySelectorAll('a, button, [role="button"]');
        allElements.forEach(el => {
            if (el.textContent && el.textContent.trim() === '登入') {
                disableElement(el, '登入功能已禁用 (Login disabled)');
            }
        });

        // Method 2: Monitor for dynamically added elements
        observeForLoginButtons();
    }

    // Function to replace video URLs with local paths
    function replaceVideoUrls() {
        if (!config.replaceVideoUrls) return;
        
        // Find all video elements and sources
        const videoElements = document.querySelectorAll('video, [data-src], [src]');
        const mediaElements = document.querySelectorAll('video source, source, [href*=".m3u8"], [href*=".mp4"], [src*=".m3u8"], [src*=".mp4"]');
        
        // Replace in video elements
        videoElements.forEach(element => {
            if (element.tagName === 'VIDEO' || element.tagName === 'SOURCE') {
                const src = element.getAttribute('src');
                if (src) {
                    const newSrc = replaceUrlIfFound(src);
                    if (newSrc !== src) {
                        element.setAttribute('src', newSrc);
                        console.log('[WOS Custom] Video URL replaced:', src, '->', newSrc);
                    }
                }
            }
        });
        
        // Replace in data attributes
        mediaElements.forEach(element => {
            const src = element.getAttribute('src') || element.getAttribute('href') || element.getAttribute('data-src');
            if (src) {
                const newSrc = replaceUrlIfFound(src);
                if (newSrc !== src) {
                    if (element.hasAttribute('src')) element.setAttribute('src', newSrc);
                    if (element.hasAttribute('href')) element.setAttribute('href', newSrc);
                    if (element.hasAttribute('data-src')) element.setAttribute('data-src', newSrc);
                    console.log('[WOS Custom] Media URL replaced:', src, '->', newSrc);
                }
            }
        });
        
        // Also replace in HLS player attributes (for video.js, hls.js, etc.)
        const scriptElements = document.querySelectorAll('script');
        scriptElements.forEach(script => {
            if (script.textContent && script.type === 'text/javascript') {
                let updated = false;
                for (const [oldUrl, newUrl] of Object.entries(config.videoMappings)) {
                    if (script.textContent.includes(oldUrl)) {
                        script.textContent = script.textContent.replace(new RegExp(oldUrl, 'g'), newUrl);
                        updated = true;
                    }
                }
                if (updated) {
                    console.log('[WOS Custom] Script video URLs replaced');
                }
            }
        });
    }

    // Observer for video URL replacements
    function observeForVideoUrls() {
        const observer = new MutationObserver(function(mutations) {
            let shouldReplace = false;
            
            mutations.forEach(function(mutation) {
                if (mutation.type === 'childList' || mutation.type === 'attributes') {
                    // Check if any new video elements or attributes were added
                    if (mutation.addedNodes.length > 0) {
                        mutation.addedNodes.forEach(function(node) {
                            if (node.nodeType === 1) {
                                if (node.tagName === 'VIDEO' || node.tagName === 'SOURCE' || 
                                    (node.getAttribute && (node.getAttribute('src') || node.getAttribute('href')))) {
                                    shouldReplace = true;
                                }
                                // Check children
                                const videoInChildren = node.querySelectorAll ? 
                                    node.querySelectorAll('video, source, [src*=".mp4"], [src*=".m3u8"]') : [];
                                if (videoInChildren.length > 0) {
                                    shouldReplace = true;
                                }
                            }
                        });
                    }
                    // Check attribute changes
                    if (mutation.type === 'attributes' && (mutation.attributeName === 'src' || mutation.attributeName === 'href')) {
                        shouldReplace = true;
                    }
                }
            });
            
            if (shouldReplace) {
                replaceVideoUrls();
            }
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ['src', 'href', 'data-src']
        });
    }

    // Function to disable an element
    function disableElement(element, customTitle = null) {
        // Skip if already disabled
        if (element.classList.contains(config.buttonDisabledClass)) {
            return;
        }

        // Add disabled attribute and class
        element.setAttribute('disabled', 'disabled');
        element.classList.add(config.buttonDisabledClass);
        
        // Visual feedback
        element.style.pointerEvents = 'none';
        element.style.opacity = '0.5';
        element.style.cursor = 'not-allowed';
        element.style.textDecoration = 'line-through';
        
        // Prevent clicks
        element.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            return false;
        }, true);
        
        // Add title to show it's disabled
        if (!element.title) {
            element.title = customTitle || '功能已禁用 (Feature disabled)';
        }
    }

    // Observer for dynamically added elements
    function observeForDownloadButtons() {
        const observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length) {
                    mutation.addedNodes.forEach(function(node) {
                        if (node.nodeType === 1) { // Element node
                            // Check if it's a download button
                            if (node.href && node.href.includes('files.worldofslaves.io')) {
                                disableElement(node);
                            }
                            // Check children
                            const links = node.querySelectorAll ? node.querySelectorAll('a[href*="files.worldofslaves.io"]') : [];
                            links.forEach(link => disableElement(link));
                        }
                    });
                }
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true,
            attributes: false,
            characterData: false
        });
    }

    // Observer for dynamically added login buttons
    function observeForLoginButtons() {
        const observer = new MutationObserver(function(mutations) {
            mutations.forEach(function(mutation) {
                if (mutation.addedNodes.length) {
                    mutation.addedNodes.forEach(function(node) {
                        if (node.nodeType === 1) { // Element node
                            // Check if it contains "登入" text
                            if (node.textContent && node.textContent.includes('登入')) {
                                if (node.textContent.trim() === '登入') {
                                    disableElement(node, '登入功能已禁用 (Login disabled)');
                                }
                            }
                            // Check children
                            const buttons = node.querySelectorAll ? node.querySelectorAll('a, button, [role="button"]') : [];
                            buttons.forEach(btn => {
                                if (btn.textContent && btn.textContent.trim() === '登入') {
                                    disableElement(btn, '登入功能已禁用 (Login disabled)');
                                }
                            });
                        }
                    });
                }
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true,
            attributes: false,
            characterData: false
        });
    }

    // Main initialization function
    function init() {
        console.log('[WOS Custom] Initializing modifications...');
        
        // Run immediately for static elements
        disableDownloadButton();
        if (config.disableLogin) {
            disableLoginButton();
        }
        if (config.replaceVideoUrls) {
            replaceVideoUrls();
            observeForVideoUrls();
        }
        
        // Re-run periodically for dynamic elements (React app)
        const checkInterval = setInterval(() => {
            disableDownloadButton();
            if (config.disableLogin) {
                disableLoginButton();
            }
            if (config.replaceVideoUrls) {
                replaceVideoUrls();
            }
        }, 500);
        
        // Stop checking after 15 seconds (increased from 10 to handle video loading)
        setTimeout(() => {
            clearInterval(checkInterval);
            console.log('[WOS Custom] Initialization complete');
        }, 15000);
    }

    // Run when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
