from django.contrib import admin

from .models import Banner, ContactModel, Newsletter, SiteSettings
from .tones import TonedImageAdminMixin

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


@admin.register(Banner)
class BannerAdmin(TonedImageAdminMixin, admin.ModelAdmin):
    list_display = ('title', 'image_tag', 'active', 'order')
    list_editable = ('active', 'order')
    readonly_fields = ('image_tag',)


@admin.register(Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ('email', 'created')
    search_fields = ('email',)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('ظاهر', {'fields': ('palette', 'visitor_palette')}),
        ('تماس', {'fields': ('phone', 'email', 'address', 'map_url')}),
        ('ارسال', {'fields': ('shipping_cost', 'free_shipping_from')}),
        ('معرفی', {'fields': ('short_about', 'about')}),
        ('شبکه‌های اجتماعی', {'fields': ('instagram', 'telegram', 'twitter', 'facebook', 'youtube')}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
