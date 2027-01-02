import { toPersian } from './digits.js';

/** عدد کنار آیکون های سربرگ: cart، favorite یا compare */
export function setCounter(kind, count) {
    document.querySelectorAll(`[data-counter="${kind}"]`).forEach(counter => {
        counter.dataset.count = count;
        counter.textContent = toPersian(count);
    });
}
