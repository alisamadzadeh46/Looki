import { setCounter } from './counters.js';
import { onSubmit, submit } from './http.js';
import { toast } from './toast.js';

function show(data) {
    setCounter('cart', data.count);
    document.querySelectorAll('.js-mini-cart').forEach(box => { box.innerHTML = data.mini_cart; });
    toast(data.message, data.ok);
}

for (const selector of ['.js-add-to-cart', '.js-cart-remove']) {
    onSubmit(selector, (form, event) => {
        event.preventDefault();
        submit(form, show);
    });
}

// صفحه سبد: بعد از کمی مکث، تعداد تازه فرستاده می شود
let timer;
document.addEventListener('change', event => {
    const form = event.target.closest('.js-cart-quantity');
    if (!form) return;
    clearTimeout(timer);
    timer = setTimeout(() => form.submit(), 500);
});
