from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class ExcelImportForm(forms.Form):
    excel_file = forms.FileField(
        label=_('Excel File'),
        help_text=_('Upload an .xlsx file to import products. Required columns: Vendor, Category, Name, Slug, Description, Price, Stock')
    )
    
    def clean_excel_file(self):
        file = self.cleaned_data.get('excel_file')
        if not file.name.endswith('.xlsx'):
            raise ValidationError(_('Please upload a valid .xlsx file.'))
        return file
