from django.contrib import admin
from .models import Profile, Product, Bill, BillItem


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone']
    readonly_fields = ['created_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'seller', 'price', 'stock', 'created_at']
    list_filter = ['created_at', 'seller']
    search_fields = ['name', 'seller__username']
    readonly_fields = ['created_at', 'updated_at']


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 0
    readonly_fields = ['total']


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ['bill_id', 'seller', 'buyer', 'grand_total', 'created_at']
    search_fields = ['bill_id', 'seller__username', 'buyer__username']
    list_filter = ['created_at', 'seller']
    readonly_fields = ['bill_id', 'qr_code', 'created_at', 'updated_at']
    inlines = [BillItemInline]


@admin.register(BillItem)
class BillItemAdmin(admin.ModelAdmin):
    list_display = ['bill', 'product_name', 'quantity', 'price', 'total']
    search_fields = ['product_name', 'bill__bill_id']
    list_filter = ['bill__created_at']
