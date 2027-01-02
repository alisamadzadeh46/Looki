import { setCounter } from './counters.js';
import { onSubmit, submit } from './http.js';
import { toast } from './toast.js';

onSubmit('.js-toggle', (form, event) => {
    event.preventDefault();
    const { toggle } = form.querySelector('button').dataset;
    submit(form, data => {
        if (data.login_url) {
            location.href = data.login_url;
            return;
        }
        // یک کالا ممکن است در چند ردیف صفحه باشد
        document.querySelectorAll(`[data-toggle="${toggle}"]`).forEach(button => {
            button.setAttribute('aria-pressed', data.active);
        });
        setCounter(data.kind, data.count);
        toast(data.message, data.ok);
    });
});
