/**
 * Dashboard page - simple animations on load
 */
document.addEventListener('DOMContentLoaded', function () {
    // Animate chart bars on load
    const bars = document.querySelectorAll('.chart-bar');
    bars.forEach(function (bar, index) {
        const height = bar.style.height;
        bar.style.height = '0%';
        setTimeout(function () {
            bar.style.height = height;
        }, 100 + index * 100);
    });
});
