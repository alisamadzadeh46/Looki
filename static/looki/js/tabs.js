// ردیف چیپ ها با role="tablist"؛ با جهت های صفحه کلید هم جابه جا می شود

function select(tab) {
    tab.closest('[role="tablist"]').querySelectorAll('[role="tab"]').forEach(item => {
        const active = item === tab;
        item.setAttribute('aria-selected', active);
        item.tabIndex = active ? 0 : -1;
        document.getElementById(item.getAttribute('aria-controls')).hidden = !active;
    });
}

document.querySelectorAll('[role="tablist"]').forEach(list => {
    const tabs = [...list.querySelectorAll('[role="tab"]')];
    list.addEventListener('click', event => {
        const tab = event.target.closest('[role="tab"]');
        if (tab) select(tab);
    });
    list.addEventListener('keydown', event => {
        // در صفحه راست به چپ، کلید چپ یعنی بعدی
        const step = { ArrowLeft: 1, ArrowRight: -1 }[event.key];
        if (!step) return;
        const next = tabs[(tabs.indexOf(document.activeElement) + step + tabs.length) % tabs.length];
        select(next);
        next.focus();
    });
});
