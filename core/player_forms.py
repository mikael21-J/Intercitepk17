from django import forms
from .models import Player


class PlayerRegistrationForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ['full_name', 'number', 'position', 'date_of_birth', 'height_cm', 'weight_kg', 'photo']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Nom complet du joueur'
            }),
            'number': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500',
                'placeholder': 'Numero de maillot (1-99)',
                'min': 1,
                'max': 99
            }),
            'position': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500',
                'type': 'date'
            }),
            'height_cm': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500',
                'placeholder': 'Taille en cm'
            }),
            'weight_kg': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500',
                'placeholder': 'Poids en kg'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700'
            })
        }
        labels = {
            'full_name': 'Nom complet',
            'number': 'Numero de maillot',
            'position': 'Poste',
            'date_of_birth': 'Date de naissance',
            'height_cm': 'Taille (cm)',
            'weight_kg': 'Poids (kg)',
            'photo': 'Photo du joueur'
        }

    def clean_number(self):
        number = self.cleaned_data.get('number')
        if number and (number < 1 or number > 99):
            raise forms.ValidationError('Le numero de maillot doit etre entre 1 et 99.')
        return number
