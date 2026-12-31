from django.contrib import admin

from .models import ContactModel, Newsletter, SiteSettings, Slider

admin.site.site_header = 'پنل مدیریت لوکی'
admin.site.site_title = 'لوکی'
admin.site.index_title = 'پنل مدیریتی'


@admin.register(ContactModel)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'email', 'is_read', 'created')
    list_editable = ('is_read',)
    list_filter = ('is_read',)
    search_fields = ('name', 'email', 'subject')
    readonly_fields = ('name', 'email', 'subject', 'message', 'created')

    def has_add_permission(self, request):
        return False


@admin.register(Slider)
class SliderAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'image_tag', 'main_slider', 'second_slider', 'third_slider', 'order')
    list_editable = ('order',)
    readonly_fields = ('image_tag',)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('email', 'created')
    search_fields = ('email',)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('تماس', {'fields': ('phone', 'email', 'address', 'map_url')}),
        ('ارسال', {'fields': ('shipping_cost', 'free_shipping_from')}),
        ('معرفی', {'fields': ('short_about', 'about')}),
        ('شبکه های اجتماعی', {'fields': ('instagram', 'telegram', 'twitter', 'facebook', 'youtube')}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
