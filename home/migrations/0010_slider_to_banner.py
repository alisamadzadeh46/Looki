import django.core.validators
from django.db import migrations, models

import home.tones


def keep_main_sliders(apps, schema_editor):
    """دو ردیف دیگر اسلایدرهای قدیمی عکس های آماده با نوشته بودند و در صفحه اصلی جدید جایی ندارند"""
    Banner = apps.get_model('home', 'Banner')
    Banner.objects.filter(title=None).update(title='بنر')
    Banner.objects.filter(subtitle=None).update(subtitle='')
    Banner.objects.filter(main_slider=False).update(active=False)
    for banner in Banner.objects.exclude(image=''):
        banner.tone = home.tones.photo_tone(banner.image, ('top-right', 'bottom-right'))
        # بنری که فایل عکسش دیگر نیست نباید با جای خالی در صفحه اصلی بیاید
        banner.active = banner.active and bool(banner.tone)
        banner.save(update_fields=['tone', 'active'])


class Migration(migrations.Migration):

    dependencies = [
        ('home', '0009_newsletter_sitesettings_alter_contactmodel_options_and_more'),
    ]

    operations = [
        migrations.RenameModel('Slider', 'Banner'),
        migrations.AlterModelOptions(
            name='banner',
            options={'ordering': ('order', 'id'), 'verbose_name': 'بنر', 'verbose_name_plural': 'بنرها'},
        ),
        migrations.RenameField('banner', 'name', 'title'),
        migrations.RenameField('banner', 'description', 'subtitle'),
        migrations.AddField(
            model_name='banner',
            name='active',
            field=models.BooleanField(default=True, verbose_name='نمایش در صفحه اصلی'),
        ),
        migrations.AddField(
            model_name='banner',
            name='tone',
            field=models.CharField(
                blank=True, help_text='خالی بگذارید تا از گوشه های عکس برداشته شود', max_length=7,
                validators=[django.core.validators.RegexValidator('^#[0-9a-fA-F]{6}$',
                                                                  'رنگ را به شکل #e0dcdb وارد کنید')],
                verbose_name='رنگ زمینه عکس'),
        ),
        migrations.RunPython(keep_main_sliders, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='banner',
            name='title',
            field=models.CharField(max_length=50, verbose_name='عنوان'),
        ),
        migrations.AlterField(
            model_name='banner',
            name='subtitle',
            field=models.CharField(blank=True, max_length=100, verbose_name='توضیح کوتاه'),
        ),
        migrations.AlterField(
            model_name='banner',
            name='image',
            field=models.ImageField(help_text='عکس افقی؛ سمت راست آن برای نوشته خالی باشد', upload_to='banners/',
                                    verbose_name='تصویر'),
        ),
        migrations.RemoveField('banner', 'discount'),
        migrations.RemoveField('banner', 'main_slider'),
        migrations.RemoveField('banner', 'second_slider'),
        migrations.RemoveField('banner', 'third_slider'),
    ]
