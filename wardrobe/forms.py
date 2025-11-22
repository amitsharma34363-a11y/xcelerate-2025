from django import forms
from .models import ClothingItem, Outfit, Feedback, WearEvent, LaundryItem


class ClothingItemForm(forms.ModelForm):
    class Meta:
        model = ClothingItem
        fields = ['name', 'category', 'photo', 'brand', 'favorite']


class OutfitForm(forms.ModelForm):
    class Meta:
        model = Outfit
        fields = ['name', 'items', 'photo', 'occasion', 'weather_tag', 'planned_date', 'is_shared']
        widgets = {
            'items': forms.CheckboxSelectMultiple,
            'planned_date': forms.DateInput(attrs={'type': 'date'}),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['comment', 'rating']


class WearEventForm(forms.ModelForm):
    class Meta:
        model = WearEvent
        fields = ['item', 'date']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class LaundryItemForm(forms.ModelForm):
    class Meta:
        model = LaundryItem
        fields = ['item', 'status', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional notes...'}),
        }
