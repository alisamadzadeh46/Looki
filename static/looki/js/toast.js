const box = document.getElementById('toast');
let timer;

export function toast(message, ok = true) {
    clearTimeout(timer);
    box.textContent = message;
    box.classList.toggle('is-error', !ok);
    // دوباره باز می شود تا روی پنجره ای که تازه باز شده هم دیده شود
    if (box.matches(':popover-open')) box.hidePopover();
    box.showPopover();
    timer = setTimeout(() => box.hidePopover(), 3500);
}
