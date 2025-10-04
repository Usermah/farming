from django.contrib import admin
from .models import Product, Order, OrderItem

# ----------------------------
# Admin site customization
# ----------------------------
admin.site.site_header = "Farm2Market Admin"        # Top left header
admin.site.site_title = "Farm2Market Admin Portal"  # Browser tab title
admin.site.index_title = "Manage Farm2Market Data"  # Index page title

# ----------------------------
# Product admin
# ----------------------------
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'created_at')  # Ensure these fields exist
    search_fields = ('name',)
    list_filter = ('created_at',)

# ----------------------------
# OrderItem inline
# ----------------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

# ----------------------------
# Order admin
# ----------------------------
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'customer_email', 'phone', 'address', 'paid', 'created_at')
    search_fields = ('customer_name', 'customer_email')
    list_filter = ('paid', 'created_at')
    inlines = [OrderItemInline]
