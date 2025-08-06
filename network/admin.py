from django.contrib import admin
from django.utils.html import format_html
from network.models import NetworkNode, Product, Contact

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('email', 'country', 'city')
    list_filter = ('country', 'city')
    search_fields = ('city', 'street')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'model', 'release_date')
    search_fields = ('name', 'model')

class CountryCityFilter(admin.SimpleListFilter):
    title = 'Город'
    parameter_name = 'city'

    def lookups(self, request, model_admin):
        cities = Contact.objects.values_list('city', flat=True).distinct()
        return [(city, city) for city in cities]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(contact__city=self.value())
        return queryset

@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = ('name', 'node_type', 'supplier_link', 'debt', 'created_at')
    list_filter = (CountryCityFilter, 'node_type')
    readonly_fields = ('node_type',)
    actions = ['clear_debt']

    def supplier_link(self, obj):
        if obj.supplier:
            url = f"/admin/electronics/networknode/{obj.supplier.id}/change/"
            return format_html('<a href="{}">{}</a>', url, obj.supplier)
        return "-"
    supplier_link.short_description = 'Поставщик'

    def clear_debt(self, request, queryset):
        updated = queryset.update(debt=0)
        self.message_user(request, f"Очищена задолженность для {updated} объектов")
    clear_debt.short_description = "Обнулить задолженность"
