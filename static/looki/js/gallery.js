// عکس های دیگر کالا در صفحه محصول

document.querySelectorAll('.js-gallery').forEach(gallery => {
    const photo = gallery.querySelector('[data-photo]');
    gallery.addEventListener('click', event => {
        const thumb = event.target.closest('[data-image]');
        if (!thumb) return;
        photo.src = thumb.dataset.image;
        gallery.querySelectorAll('[data-image]').forEach(item => item.setAttribute('aria-pressed', item === thumb));
    });
});
