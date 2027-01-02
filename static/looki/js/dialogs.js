import { getHtml } from './http.js';

document.addEventListener('click', async event => {
    const opener = event.target.closest('[data-open]');
    if (opener) {
        event.preventDefault();
        document.getElementById(opener.dataset.open).showModal();
        return;
    }

    if (event.target.closest('[data-close]')) {
        event.target.closest('dialog').close();
        return;
    }

    // کلیک روی پس زمینه تیره
    if (event.target.matches('dialog')) {
        const box = event.target.getBoundingClientRect();
        const inside = event.clientX >= box.left && event.clientX <= box.right
            && event.clientY >= box.top && event.clientY <= box.bottom;
        if (!inside) event.target.close();
        return;
    }

    const quick = event.target.closest('.js-quick-view');
    if (quick) {
        const dialog = document.getElementById('quick-view');
        try {
            dialog.innerHTML = await getHtml(quick.dataset.url);
            dialog.showModal();
        } catch {
            location.href = quick.closest('.card').querySelector('a').href;
        }
    }
});
