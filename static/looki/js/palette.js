// پالت صفحه اصلی: با انتخاب هر خانه کوچک، همان کالا در خانه بزرگ نشان داده می شود

document.querySelectorAll('.js-palette').forEach(palette => {
    const pans = [...palette.querySelectorAll('[data-pan]')];
    const slides = [...palette.querySelectorAll('[data-slide]')];

    palette.addEventListener('click', event => {
        const pan = event.target.closest('[data-pan]');
        if (!pan || event.ctrlKey || event.metaKey || event.shiftKey) return;
        event.preventDefault();
        pans.forEach(item => item.setAttribute('aria-current', item === pan));
        slides.forEach(slide => { slide.hidden = slide.dataset.slide !== pan.dataset.pan; });
    });
});
