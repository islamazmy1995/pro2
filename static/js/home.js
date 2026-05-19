/**
 * Landing page interactions: newsletter, smooth scroll, scroll animations.
 */
document.addEventListener('DOMContentLoaded', function () {
    // Newsletter form (demo — shows alert, no backend)
    const newsletterForm = document.getElementById('newsletter-form');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', function (e) {
            e.preventDefault();
            const email = newsletterForm.querySelector('input[type="email"]').value;
            if (email) {
                alert('Thanks for subscribing! We\'ll send deals to ' + email);
                newsletterForm.reset();
            }
        });
    }

    // Smooth scroll for anchor links (#shop, #categories)
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            const target = document.querySelector(targetId);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });

    // Fade-in cards on scroll (simple intersection observer)
    const observer = new IntersectionObserver(
        function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-in');
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.1, rootMargin: '0px 0px -40px 0px' }
    );

    document.querySelectorAll('.product-card, .testimonial-card, .why-card, .category-card').forEach(function (el) {
        el.classList.add('animate-ready');
        observer.observe(el);
    });
});
