const root = document.documentElement;
const YEAR = 60 * 60 * 24 * 365;

function remember(name, value) {
    document.cookie = `looki_${name}=${value}; path=/; max-age=${YEAR}; samesite=lax`;
}

function refresh() {
    document.querySelectorAll('[data-toggle-theme]').forEach(button => {
        button.setAttribute('aria-checked', root.dataset.theme === 'dark');
    });
    document.querySelectorAll('[data-set-theme]').forEach(button => {
        button.setAttribute('aria-pressed', button.dataset.setTheme === root.dataset.theme);
    });
    document.querySelectorAll('[data-set-palette]').forEach(button => {
        button.setAttribute('aria-pressed', button.dataset.setPalette === root.dataset.palette);
    });
}

function setTheme(theme) {
    root.dataset.theme = theme;
    remember('theme', theme);
    refresh();
}

document.addEventListener('click', event => {
    const theme = event.target.closest('[data-set-theme]');
    if (theme) setTheme(theme.dataset.setTheme);

    if (event.target.closest('[data-toggle-theme]')) setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark');

    const palette = event.target.closest('[data-set-palette]');
    if (palette) {
        root.dataset.palette = palette.dataset.setPalette;
        remember('palette', palette.dataset.setPalette);
        refresh();
    }

    // کلیک بیرون از منوهای بازشو آن ها را می بندد
    document.querySelectorAll('.js-appearance[open], .js-menu[open]').forEach(menu => {
        if (!menu.contains(event.target)) menu.open = false;
    });
});

document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    document.querySelectorAll('.js-appearance[open], .js-menu[open]').forEach(menu => {
        menu.open = false;
        menu.querySelector('summary').focus();
    });
});

refresh();
