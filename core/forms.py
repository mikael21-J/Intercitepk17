from django import forms
from .models import Team, Match, Stadium, Publication


class PublicationForm(forms.ModelForm):
    """Formulaire pour créer/modifier une publication"""

    class Meta:
        model = Publication
        fields = ['title', 'description', 'image', 'published_at', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Titre de la publication',
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Contenu de la publication',
                'rows': 6,
            }),
            'image': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700'
            }),
            'published_at': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white',
                'type': 'datetime-local',
            }),
            'is_published': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 text-primary',
            }),
        }
        labels = {
            'title': 'Titre de la publication',
            'description': 'Contenu',
            'image': 'Image (optionnel)',
            'published_at': 'Date et heure de publication',
            'is_published': 'Publier immédiatement',
        }


class MatchScheduleForm(forms.ModelForm):
    class Meta:
        model = Match
        fields = ['team_a', 'team_b', 'date', 'stadium', 'is_return_leg']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white'}),
            'team_a': forms.Select(attrs={'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white'}),
            'team_b': forms.Select(attrs={'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white'}),
            'stadium': forms.Select(attrs={'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white'}),
            'is_return_leg': forms.CheckboxInput(attrs={'class': 'h-4 w-4 text-primary'}),
        }
        labels = {
            'team_a': 'Équipe A',
            'team_b': 'Équipe B',
            'date': 'Date et heure',
            'stadium': 'Stade',
            'is_return_leg': 'Match retour',
        }

    def clean(self):
        cleaned_data = super().clean()
        team_a = cleaned_data.get('team_a')
        team_b = cleaned_data.get('team_b')

        if team_a and team_b and team_a == team_b:
            raise forms.ValidationError('Les deux équipes doivent être différentes.')

        if team_a and team_b and team_a.group and team_b.group and team_a.group != team_b.group:
            raise forms.ValidationError('Les équipes doivent appartenir à la même poule.')

        return cleaned_data


class TeamRegistrationForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name', 'city', 'group', 'coach_name', 'contact_email', 'logo']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': "Nom de l'équipe"
            }),
            'city': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Ville'
            }),
            'group': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-blue-500',
            }),
            'coach_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': "Nom de l'entraîneur"
            }),
            'contact_email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Email de contact'
            }),
            'logo': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700'
            })
        }
        labels = {
            'name': "Nom de l'équipe",
            'city': 'Ville',
            'group': 'Poule',
            'coach_name': 'Entraîneur',
            'contact_email': 'Email de contact',
            'logo': "Logo de l'équipe"
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if Team.objects.filter(name=name).exists():
            raise forms.ValidationError('Cette équipe est déjà enregistrée.')
        return name


class MatchInfoForm(forms.ModelForm):
    """Formulaire pour modifier les informations d'un match"""

    class Meta:
        model = Match
        fields = ['date', 'score_a', 'score_b', 'status', 'stadium']
        widgets = {
            'date': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'type': 'datetime-local',
            }),
            'score_a': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Buts équipe A',
                'min': '0',
            }),
            'score_b': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
                'placeholder': 'Buts équipe B',
                'min': '0',
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
            }),
            'stadium': forms.Select(attrs={
                'class': 'w-full px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-blue-500',
            }),
        }
        labels = {
            'date': 'Date et heure du match',
            'score_a': 'Buts équipe A',
            'score_b': 'Buts équipe B',
            'status': 'État du match',
            'stadium': 'Stade',
        }

    def clean(self):
        cleaned_data = super().clean()
        score_a = cleaned_data.get('score_a')
        score_b = cleaned_data.get('score_b')
        status = cleaned_data.get('status')

        if score_a is not None and score_a < 0:
            raise forms.ValidationError('Le score ne peut pas être négatif.')
        if score_b is not None and score_b < 0:
            raise forms.ValidationError('Le score ne peut pas être négatif.')

        if status == 'finished':
            cleaned_data['score_a'] = 0 if score_a is None else score_a
            cleaned_data['score_b'] = 0 if score_b is None else score_b

        return cleaned_data
