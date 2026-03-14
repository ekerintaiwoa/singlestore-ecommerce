import os
import django
import sys
import openpyxl

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from vendors.models import Vendor
from products.models import ProductCategory

def generate_test_excel():
    vendor = Vendor.objects.first()
    category = ProductCategory.objects.first()
    
    if not vendor or not category:
        print("Please create at least one vendor and one category in the database first.")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Products"
    
    headers = [
        "Vendor", "Category", "Name", "Slug", "Sku", "Description", 
        "Short Description", "Product Type", "Price", "Compare At Price", 
        "Cost Price", "Stock Quantity", "Low Stock Threshold", "Status"
    ]
    
    for col_num, column_title in enumerate(headers, 1):
        ws.cell(row=1, column=col_num).value = column_title
        
    ws.cell(row=2, column=1).value = vendor.store_name
    ws.cell(row=2, column=2).value = category.name
    ws.cell(row=2, column=3).value = "Test Excel Product 1"
    ws.cell(row=2, column=4).value = "test-excel-product-1"
    ws.cell(row=2, column=5).value = "TEP-001"
    ws.cell(row=2, column=6).value = "This is a test product uploaded from Excel."
    ws.cell(row=2, column=7).value = "Test short description."
    ws.cell(row=2, column=8).value = "physical"
    ws.cell(row=2, column=9).value = "19.99"
    ws.cell(row=2, column=10).value = "24.99"
    ws.cell(row=2, column=11).value = "10.00"
    ws.cell(row=2, column=12).value = "100"
    ws.cell(row=2, column=13).value = "10"
    ws.cell(row=2, column=14).value = "draft"
    
    ws.cell(row=3, column=1).value = vendor.store_name
    ws.cell(row=3, column=2).value = category.name
    ws.cell(row=3, column=3).value = "Test Excel Product 2"
    ws.cell(row=3, column=4).value = "test-excel-product-2"
    ws.cell(row=3, column=5).value = "TEP-002"
    ws.cell(row=3, column=6).value = "This is another test product uploaded from Excel."
    ws.cell(row=3, column=7).value = "Another short description."
    ws.cell(row=3, column=8).value = "physical"
    ws.cell(row=3, column=9).value = "29.99"
    ws.cell(row=3, column=10).value = ""
    ws.cell(row=3, column=11).value = ""
    ws.cell(row=3, column=12).value = "50"
    ws.cell(row=3, column=13).value = "5"
    ws.cell(row=3, column=14).value = "active"

    filename = "sample_products_upload.xlsx"
    wb.save(filename)
    print(f"Sample Excel file '{filename}' created successfully for Vendor: '{vendor.store_name}' and Category: '{category.name}'")

if __name__ == '__main__':
    generate_test_excel()
