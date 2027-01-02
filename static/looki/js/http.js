// فرم ها بدون جاوااسکریپت هم کار می کنند؛ اینجا فقط همان فرم بدون بارگذاری دوباره صفحه فرستاده می شود

export async function getHtml(url) {
    const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
    if (!response.ok) throw new Error(response.status);
    return response.text();
}

async function send(form) {
    const response = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
    });
    if (!response.ok) throw new Error(response.status);
    return response.json();
}

/** فرم را می فرستد و تا رسیدن جواب دکمه اش را غیرفعال نگه می دارد */
export async function submit(form, onData) {
    const button = form.querySelector('button:not([type="button"])');
    if (button.getAttribute('aria-busy') === 'true') return;
    button.setAttribute('aria-busy', 'true');
    try {
        onData(await send(form));
    } catch {
        // مثلا نشست کاربر تمام شده؛ فرستادن معمولی فرم نتیجه درست را نشان می دهد
        form.submit();
    } finally {
        button.removeAttribute('aria-busy');
    }
}

/** برای فرم هایی که بعدا هم به صفحه اضافه می شوند (سبد کناری و مشاهده سریع) */
export function onSubmit(selector, handler) {
    document.addEventListener('submit', event => {
        if (!event.defaultPrevented && event.target.matches(selector)) handler(event.target, event);
    });
}
