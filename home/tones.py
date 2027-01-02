"""رنگ زمینه عکس ها

هر عکس روی زمینه ای به رنگ خودش می نشیند و لبه اش دیده نمی شود. این رنگ یک بار، موقع ذخیره، از گوشه های
عکس برداشته می شود و مدیر می تواند آن را دستی عوض کند.
"""
from statistics import median

from django.core.validators import RegexValidator
from django.db import models
from PIL import Image

CORNERS = ('top-right', 'bottom-right', 'top-left', 'bottom-left')
PATCH = 6


def photo_tone(image, corners=CORNERS):
    """رنگ زمینه عکس به شکل #rrggbb؛ اگر فایل نباشد یا باز نشود رشته خالی"""
    try:
        image.open()
        with Image.open(image) as photo:
            rgba = photo.convert('RGBA')
        image.seek(0)
    except (OSError, ValueError):
        return ''
    if image._committed:
        image.close()

    # قسمت های شفاف روی زمینه سفید دیده می شوند
    flat = Image.new('RGBA', rgba.size, 'white')
    flat.alpha_composite(rgba)
    flat = flat.convert('RGB')

    width, height = flat.size
    size = min(PATCH, width, height)
    pixels = []
    for corner in corners:
        left = 0 if corner.endswith('left') else width - size
        top = 0 if corner.startswith('top') else height - size
        patch = flat.crop((left, top, left + size, top + size))
        pixels += [patch.getpixel((x, y)) for x in range(size) for y in range(size)]
    return '#{:02x}{:02x}{:02x}'.format(*(int(median(channel)) for channel in zip(*pixels)))


def luminance(tone):
    """روشنایی نسبی رنگ طبق WCAG"""
    channels = []
    for start in (1, 3, 5):
        value = int(tone[start:start + 2], 16) / 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    red, green, blue = channels
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


class TonedImage(models.Model):
    """مدلی که فیلد image دارد و رنگ زمینه همان عکس را نگه می دارد"""
    tone_corners = CORNERS

    tone = models.CharField(max_length=7, blank=True, verbose_name='رنگ زمینه عکس',
                            validators=[RegexValidator(r'^#[0-9a-fA-F]{6}$', 'رنگ را به شکل #e0dcdb وارد کنید')],
                            help_text='خالی بگذارید تا از گوشه های عکس برداشته شود')

    class Meta:
        abstract = True

    def save(self, *args, update_fields=None, **kwargs):
        if self.image and not self.tone:
            self.tone = photo_tone(self.image, self.tone_corners)
            if update_fields is not None:
                update_fields = {*update_fields, 'tone'}
        super().save(*args, update_fields=update_fields, **kwargs)

    @property
    def tone_class(self):
        """نوشته روی زمینه تیره سفید می شود و زمینه خیلی روشن یک خط دور می گیرد"""
        if not self.tone:
            return ''
        light = luminance(self.tone)
        if light < 0.22:
            return 'is-dark'
        return 'is-pale' if light > 0.86 else ''


class TonedImageAdminMixin:
    """با عوض شدن عکس، رنگ قبلی هم باید دوباره حساب شود"""

    def save_model(self, request, obj, form, change):
        if 'image' in form.changed_data and 'tone' not in form.changed_data:
            obj.tone = ''
        super().save_model(request, obj, form, change)
