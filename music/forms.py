from django import forms
from .models import BandMember


class BandMemberForm(forms.ModelForm):
    class Meta:
        model = BandMember
        fields = ['band', 'name', 'instrument', 'joined_year', 'bio']
        widgets = {
            'band': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Member name'}),
            'instrument': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Instrument'}),
            'joined_year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Year joined'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Biography'}),
        }
