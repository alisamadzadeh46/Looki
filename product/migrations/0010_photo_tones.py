import django.core.validators
from django.db import migrations, models

import home.tones


def fill_tones(apps, schema_editor):
    for product in apps.get_model('product', 'Product').objects.exclude(image=''):
        product.tone = home.tones.photo_tone(product.image)
        product.save(update_fields=['tone'])


class Migration(migrations.Migration):

    dependencies = [
        ('product', '0009_brand_alter_category_options_alter_images_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='category',
            name='image',
            field=models.ImageField(blank=True, help_text='برای صفحه اصلی؛ اگر خالی باشد عکس یکی از کالاهای دسته نمایش داده می شود', upload_to='categories/', verbose_name='تصویر'),
        ),
        migrations.AddField(
            model_name='category',
            name='tone',
            field=models.CharField(blank=True, help_text='خالی بگذارید تا از گوشه های عکس برداشته شود', max_length=7, validators=[django.core.validators.RegexValidator('^#[0-9a-fA-F]{6}$', 'رنگ را به شکل #e0dcdb وارد کنید')], verbose_name='رنگ زمینه عکس'),
        ),
        migrations.AddField(
            model_name='product',
            name='palette_order',
            field=models.PositiveSmallIntegerField(blank=True, help_text='از ۱ تا ۶؛ اگر خالی باشد این کالا در پالت نیست', null=True, verbose_name='جایگاه در پالت صفحه اصلی'),
        ),
        migrations.AddField(
            model_name='product',
            name='tone',
            field=models.CharField(blank=True, help_text='خالی بگذارید تا از گوشه های عکس برداشته شود', max_length=7, validators=[django.core.validators.RegexValidator('^#[0-9a-fA-F]{6}$', 'رنگ را به شکل #e0dcdb وارد کنید')], verbose_name='رنگ زمینه عکس'),
        ),
        migrations.RunPython(fill_tones, migrations.RunPython.noop),
    ]
