import { toNumber, toPersian } from './digits.js';
import { onSubmit } from './http.js';

onSubmit('.js-confirm', (form, event) => {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
});

// نمایش رمز عبور
document.addEventListener('click', event => {
    const button = event.target.closest('.js-reveal');
    if (!button) return;
    const input = button.parentElement.querySelector('input');
    const hidden = input.type === 'password';
    input.type = hidden ? 'text' : 'password';
    button.setAttribute('aria-label', hidden ? 'پنهان کردن رمز' : 'نمایش رمز');
});

// تعداد کالا
function setQuantity(input, value) {
    const quantity = Math.min(Math.max(value || 1, 1), Number(input.dataset.max));
    input.value = toPersian(quantity);
}

document.addEventListener('click', event => {
    const button = event.target.closest('.js-stepper [data-step]');
    if (!button) return;
    const input = button.parentElement.querySelector('input');
    const before = input.value;
    setQuantity(input, toNumber(input.value) + Number(button.dataset.step));
    if (input.value !== before) input.dispatchEvent(new Event('change', { bubbles: true }));
});

document.addEventListener('change', event => {
    if (event.target.matches('.js-stepper input')) setQuantity(event.target, toNumber(event.target.value));
});
