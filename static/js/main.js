/**
 * DMSD Fashion - Main Frontend Interactive Logic
 */

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');

// Global Toast Notification Helper
function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '2000';
        document.body.appendChild(container);
    }

    const toastEl = document.createElement('div');
    const bgClass = type === 'error' ? 'bg-danger' : (type === 'warning' ? 'bg-warning text-dark' : 'bg-success');
    toastEl.className = `toast align-items-center text-white ${bgClass} border-0 shadow show mb-2`;
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;

    container.appendChild(toastEl);
    setTimeout(() => {
        toastEl.remove();
    }, 4000);
}

// Update Cart Badge Count
function updateCartBadge(count) {
    const badge = document.getElementById('cart-badge');
    if (badge) {
        badge.innerText = count;
        badge.classList.add('animate-bounce');
        setTimeout(() => badge.classList.remove('animate-bounce'), 400);
    }
}

// ==========================================================================
// SCROLL PROGRESS BAR & INTERSECTION OBSERVER SCROLL REVEAL ANIMATIONS
// ==========================================================================
document.addEventListener('DOMContentLoaded', function () {
    // 1. Top Reading Scroll Progress Bar
    let progressBar = document.getElementById('scroll-progress-bar');
    if (!progressBar) {
        progressBar = document.createElement('div');
        progressBar.id = 'scroll-progress-bar';
        document.body.prepend(progressBar);
    }

    window.addEventListener('scroll', function () {
        const scrollTop = window.scrollY || document.documentElement.scrollTop;
        const docHeight = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
        progressBar.style.width = scrolled + '%';
    }, { passive: true });

    // 2. Scroll Reveal Observer for Cards, Banners, and Sections
    const targets = document.querySelectorAll(
        '.product-card, .metric-card, .seller-meter-card, .admin-kpi-card, .hero-banner, section, .card, .table-responsive'
    );

    if ('IntersectionObserver' in window) {
        const scrollObserver = new IntersectionObserver(function (entries, observer) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-revealed');
                    observer.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.05,
            rootMargin: '0px 0px -30px 0px'
        });

        targets.forEach(function (el, index) {
            el.classList.add('reveal-on-scroll');
            if (el.classList.contains('product-card')) {
                const delay = (index % 4) + 1;
                el.classList.add('reveal-delay-' + delay);
            }
            scrollObserver.observe(el);
        });
    } else {
        targets.forEach(function (el) {
            el.classList.add('is-revealed');
        });
    }
});
