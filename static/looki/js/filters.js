import { grouped } from './digits.js';

// نوار قیمت با دو دستگیره
document.querySelectorAll('.js-price').forEach(box => {
    const [start, end] = box.querySelectorAll('input[type="range"]');
    const [startText, endText] = box.querySelectorAll('output');
    const low = Number(start.min);
    const high = Number(start.max);

    function refresh(event) {
        // دستگیره ها از روی هم رد نمی شوند
        if (Number(start.value) > Number(end.value)) {
            if (event?.target === start) start.value = end.value;
            else end.value = start.value;
        }
        const percent = value => `${(value - low) / (high - low) * 100}%`;
        box.style.setProperty('--start', percent(start.value));
        box.style.setProperty('--end', percent(end.value));
        startText.textContent = grouped(start.value);
        endText.textContent = grouped(end.value);
        // اگر دستگیره ها ته نوار روی هم بیفتند، آنی که هنوز جای حرکت دارد باید بالا باشد
        start.style.zIndex = Number(start.value) > (low + high) / 2 ? 2 : '';
    }

    box.addEventListener('input', refresh);
    refresh();
});

// چیزی که انتخاب نشده در آدرس صفحه هم نیاید
document.querySelectorAll('.js-filters').forEach(form => {
    form.addEventListener('formdata', event => {
        const { formData } = event;
        const { min, max } = form.elements.min_price ?? {};
        if (formData.get('min_price') === min) formData.delete('min_price');
        if (formData.get('max_price') === max) formData.delete('max_price');
        for (const name of ['q', 'sort']) if (!formData.get(name)) formData.delete(name);
    });
});
