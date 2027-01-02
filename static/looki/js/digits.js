const PERSIAN = '۰۱۲۳۴۵۶۷۸۹';
const ARABIC = '٠١٢٣٤٥٦٧٨٩';

export const toPersian = value => String(value).replace(/\d/g, digit => PERSIAN[digit]);

export const grouped = value => toPersian(Number(value).toLocaleString('en-US').replaceAll(',', '٬'));

export function toNumber(text) {
    const latin = String(text).replace(/[۰-۹٠-٩]/g, digit => {
        const index = PERSIAN.indexOf(digit);
        return index < 0 ? ARABIC.indexOf(digit) : index;
    });
    return parseInt(latin, 10);
}
