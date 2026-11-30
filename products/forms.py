from django import forms
from .models import Product, ProductImage, ProductVariant
from categories.models import Category

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'category', 'name', 'brand', 'description', 'price', 'original_price', 'stock',
            'fabric', 'colour', 'pattern', 'fit_type', 'sleeve_type', 'neck_type', 'length',
            'occasion', 'care_instructions', 'is_active'
        ]
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Pure Kanchipuram Silk Saree'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Meera Heritage'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Provide styling details, weave type, wash care...'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Selling Price (₹)'}),
            'original_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'MRP / Original Price (₹)'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Total Available Stock'}),
            
            # Specifications
            'fabric': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 100% Mulberry Silk / Cotton'}),
            'colour': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Royal Blue / Maroon'}),
            'pattern': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Zari Floral Weave'}),
            'fit_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Regular / Slim / A-Line'}),
            'sleeve_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 3/4th Sleeve / Full Sleeve / Sleeveless'}),
            'neck_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. V-Neck / Round / Collar'}),
            'length': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Midi / Maxi / Ankle-Length / 6.2 Meters'}),
            'occasion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Wedding / Festive / Casual'}),
            'care_instructions': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Dry Clean Only / Gentle Machine Wash'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image', 'view_type', 'is_primary']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'view_type': forms.Select(attrs={'class': 'form-select'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ProductVariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariant
        fields = ['size', 'colour_name', 'stock', 'additional_price']
        widgets = {
            'size': forms.Select(attrs={'class': 'form-select'}),
            'colour_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Variant Color'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'additional_price': forms.NumberInput(attrs={'class': 'form-control'}),
        }
