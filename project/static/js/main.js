window.addEventListener('DOMContentLoaded', () => {
    document.body.style.opacity = '0';
    requestAnimationFrame(() => {
        document.body.style.transition = 'opacity 220ms ease-in';
        document.body.style.opacity = '1';
    });
});
