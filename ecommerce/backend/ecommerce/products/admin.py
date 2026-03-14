from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    ProductCategory, Product, ProductImage,
    ProductVariant, ProductReview, ProductAttribute,
    Wishlist, ProductView
)
from .forms import ExcelImportForm
import openpyxl
from django.shortcuts import render, redirect
from django.urls import path
from django.http import HttpResponse
from django.contrib import messages
from decimal import Decimal


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'is_active', 'display_order']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ['parent']
    ordering = ['display_order', 'name']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0


class ProductAttributeInline(admin.TabularInline):
    model = ProductAttribute
    extra = 1


class ProductReviewInline(admin.TabularInline):
    model = ProductReview
    extra = 0
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['user']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    change_list_template = "admin/products/product/change_list.html"

    list_display = [
        'name', 'category', 'price',
        'stock_quantity', 'status', 'is_featured',
        'rating', 'total_sales', 'created_at'
    ]
    list_filter = [
        'status', 'is_featured', 'is_bestseller',
        'product_type', 'category', 'created_at'
    ]
    search_fields = [
        'name', 'sku', 'description'
    ]
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ['category']
    inlines = [
        ProductImageInline, ProductVariantInline,
        ProductAttributeInline, ProductReviewInline
    ]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': (
                'category', 'name', 'slug', 'sku',
                'description', 'short_description', 'product_type'
            )
        }),
        (_('Pricing'), {
            'fields': (
                'price', 'compare_at_price', 'cost_price'
            )
        }),
        (_('Inventory'), {
            'fields': (
                'stock_quantity', 'stock_status', 'low_stock_threshold',
                'has_variants'
            )
        }),
        (_('Media'), {
            'fields': ('featured_image',)
        }),
        (_('Status'), {
            'fields': ('status', 'is_featured', 'is_bestseller')
        }),
        (_('Shipping'), {
            'fields': ('weight', 'dimensions'),
            'description': 'Dimensions format: {"length": 10, "width": 10, "height": 10}'
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description', 'tags'),
            'classes': ('collapse',)
        }),
        (_('Statistics'), {
            'fields': (
                'rating', 'total_reviews', 'total_sales',
                'view_count', 'wishlist_count'
            ),
            'classes': ('collapse',)
        }),
    )
    
    actions = [
        'make_active', 'make_inactive', 'make_featured',
        'mark_as_bestseller', 'export_as_excel'
    ]
    
    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-excel/', self.admin_site.admin_view(self.import_excel), name='product_import_excel'),
        ]
        return my_urls + urls
        
    def import_excel(self, request):
        if request.method == "POST":
            form = ExcelImportForm(request.POST, request.FILES)
            if form.is_valid():
                excel_file = request.FILES["excel_file"]
                
                try:
                    wb = openpyxl.load_workbook(excel_file, data_only=True)
                    sheet = wb.active
                    
                    headers = [str(cell.value).strip().lower() for cell in sheet[1]]
                    
                    required_cols = ['category', 'name', 'description', 'price', 'stock quantity']
                    missing_cols = [col for col in required_cols if col not in headers]
                    if missing_cols:
                        self.message_user(request, f"Missing required columns: {', '.join(missing_cols)}", level=messages.ERROR)
                        return redirect("..")
                        
                    category_idx = headers.index('category')
                    name_idx = headers.index('name')
                    desc_idx = headers.index('description')
                    price_idx = headers.index('price')
                    stock_idx = headers.index('stock quantity')
                    
                    # Optional indices
                    slug_idx = headers.index('slug') if 'slug' in headers else None
                    sku_idx = headers.index('sku') if 'sku' in headers else None
                    short_desc_idx = headers.index('short description') if 'short description' in headers else None
                    type_idx = headers.index('product type') if 'product type' in headers else None
                    status_idx = headers.index('status') if 'status' in headers else None
                    compare_price_idx = headers.index('compare at price') if 'compare at price' in headers else None
                    cost_price_idx = headers.index('cost price') if 'cost price' in headers else None
                    low_stock_idx = headers.index('low stock threshold') if 'low stock threshold' in headers else None
                    
                    success_count = 0
                    error_count = 0
                    
                    
                    for i, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                        if not any(row): continue  # skip empty rows
                        
                        try:
                            # Required fields
                            category_name = str(row[category_idx]).strip() if row[category_idx] else ""
                            name = str(row[name_idx]).strip() if row[name_idx] else ""
                            description = str(row[desc_idx]).strip() if row[desc_idx] else ""
                            price = Decimal(str(row[price_idx])) if row[price_idx] else Decimal('0.00')
                            stock = int(row[stock_idx]) if row[stock_idx] else 0
                            
                            # Optional fields
                            slug = str(row[slug_idx]).strip() if slug_idx is not None and row[slug_idx] else ""
                            sku = str(row[sku_idx]).strip() if sku_idx is not None and row[sku_idx] else ""
                            short_description = str(row[short_desc_idx]).strip() if short_desc_idx is not None and row[short_desc_idx] else ""
                            product_type = str(row[type_idx]).strip() if type_idx is not None and row[type_idx] else Product.ProductType.PHYSICAL
                            status = str(row[status_idx]).strip() if status_idx is not None and row[status_idx] else Product.ProductStatus.DRAFT
                            try:
                                compare_at_price = Decimal(str(row[compare_price_idx])) if compare_price_idx is not None and row[compare_price_idx] else None
                            except: compare_at_price = None
                            try:
                                cost_price = Decimal(str(row[cost_price_idx])) if cost_price_idx is not None and row[cost_price_idx] else None
                            except: cost_price = None
                            low_stock = int(row[low_stock_idx]) if low_stock_idx is not None and row[low_stock_idx] else 5
                            
                            if not name:
                                self.message_user(request, f"Row {i} omitted: Name is missing.", level=messages.WARNING)
                                error_count += 1
                                continue
                                
                                
                            Product.objects.create(
                                category=category,
                                name=name,
                                slug=slug,
                                sku=sku,
                                description=description,
                                short_description=short_description,
                                product_type=product_type,
                                price=price,
                                compare_at_price=compare_at_price,
                                cost_price=cost_price,
                                stock_quantity=stock,
                                low_stock_threshold=low_stock,
                                status=status
                            )
                            success_count += 1
                            
                        except Exception as e:
                            self.message_user(request, f"Error processing row {i}: {str(e)}", level=messages.ERROR)
                            error_count += 1
                            
                    self.message_user(request, f"Import complete. Successfully imported {success_count} products. {error_count} errors.")
                    return redirect("..")
                except Exception as e:
                    self.message_user(request, f"Error reading Excel file: {str(e)}", level=messages.ERROR)
                    return redirect("..")
        else:
            form = ExcelImportForm()
            
        context = {
            'opts': self.model._meta,
            'form': form,
            'title': _('Import Products from Excel')
        }
        return render(request, "admin/products/product/excel_import.html", context)

    
    @admin.action(description=_('Make selected products active'))
    def make_active(self, request, queryset):
        queryset.update(status='active')
    
    @admin.action(description=_('Make selected products inactive'))
    def make_inactive(self, request, queryset):
        queryset.update(status='inactive')
    
    @admin.action(description=_('Mark as featured'))
    def make_featured(self, request, queryset):
        queryset.update(is_featured=True)
    
    @admin.action(description=_('Mark as bestseller'))
    def mark_as_bestseller(self, request, queryset):
        queryset.update(is_bestseller=True)
        
    @admin.action(description=_('Export selected products as Excel'))
    def export_as_excel(self, request, queryset):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Products"
        
        columns = [
            "Category", "Name", "Slug", "Sku", "Description", 
            "Short Description", "Product Type", "Price", "Compare At Price", 
            "Cost Price", "Stock Quantity", "Low Stock Threshold", "Status"
        ]
        
        # Write headers
        for col_num, column_title in enumerate(columns, 1):
            cell = ws.cell(row=1, column=col_num)
            cell.value = column_title
            
        # Write data rows
        for row_num, product in enumerate(queryset, 2):
            ws.cell(row=row_num, column=1).value = product.category.name if product.category else ""
            ws.cell(row=row_num, column=2).value = product.name
            ws.cell(row=row_num, column=3).value = product.slug
            ws.cell(row=row_num, column=4).value = product.sku
            ws.cell(row=row_num, column=5).value = product.description
            ws.cell(row=row_num, column=6).value = product.short_description
            ws.cell(row=row_num, column=7).value = product.product_type
            ws.cell(row=row_num, column=8).value = product.price
            ws.cell(row=row_num, column=9).value = product.compare_at_price
            ws.cell(row=row_num, column=10).value = product.cost_price
            ws.cell(row=row_num, column=11).value = product.stock_quantity
            ws.cell(row=row_num, column=12).value = product.low_stock_threshold
            ws.cell(row=row_num, column=13).value = product.status
            
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="products_export.xlsx"'
        wb.save(response)
        return response


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'alt_text', 'display_order', 'is_primary']
    list_filter = ['is_primary', 'created_at']
    search_fields = ['product__name', 'alt_text']
    autocomplete_fields = ['product']
    ordering = ['product', 'display_order']


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'variant_name', 'sku',
        'price', 'stock_quantity', 'is_active'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['product__name', 'variant_name', 'sku']
    autocomplete_fields = ['product']


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'user', 'rating',
        'is_verified_purchase', 'is_approved', 'created_at'
    ]
    list_filter = ['rating', 'is_verified_purchase', 'is_approved', 'created_at']
    search_fields = ['product__name', 'user__email', 'comment']
    autocomplete_fields = ['product', 'user']
    actions = ['approve_reviews']
    
    @admin.action(description=_('Approve selected reviews'))
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = ['product', 'name', 'value', 'display_order']
    search_fields = ['product__name', 'name', 'value']
    autocomplete_fields = ['product']
    ordering = ['product', 'display_order']


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'created_at']
    search_fields = ['user__email', 'product__name']
    autocomplete_fields = ['user', 'product']
    date_hierarchy = 'created_at'


@admin.register(ProductView)
class ProductViewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'ip_address', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['product__name', 'user__email', 'ip_address']
    autocomplete_fields = ['product', 'user']
    date_hierarchy = 'viewed_at'
