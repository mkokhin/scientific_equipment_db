from django import forms
from .models import Publication


class PublicationForm(forms.ModelForm):
    authors = forms.ModelMultipleChoiceField(
        queryset=None,
        widget=forms.SelectMultiple(attrs={'class': 'form-select'}),
        required=True
    )
    experiments = forms.ModelMultipleChoiceField(
        queryset=None,
        widget=forms.SelectMultiple(attrs={'class': 'form-select'}),
        required=False
    )
    keywords = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Ключевые слова через запятую'})
    )

    class Meta:
        model = Publication
        fields = [
            'title', 'authors', 'experiments', 'publication_type',
            'journal', 'conference', 'year', 'volume', 'issue', 'pages',
            'doi', 'issn', 'isbn', 'arxiv_id', 'status',
            'preprint_file', 'published_file', 'abstract', 'keywords'
        ]
        widgets = {
            'abstract': forms.Textarea(attrs={'rows': 5}),
            'year': forms.NumberInput(attrs={'min': 1900, 'max': 2100}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Only show experiments that belong to the user
            self.fields['experiments'].queryset = user.experiments.all()
            # Show all users as potential authors
            from django.contrib.auth import get_user_model
            User = get_user_model()
            self.fields['authors'].queryset = User.objects.all()
            
            # Set initial author to current user
            if not self.instance.pk:
                self.initial['authors'] = [user.pk]

    def clean_keywords(self):
        keywords = self.cleaned_data.get('keywords', '')
        # Split by comma and clean up
        if keywords:
            keywords = [k.strip() for k in keywords.split(',') if k.strip()]
            return ', '.join(keywords)
        return keywords

    def clean(self):
        cleaned_data = super().clean()
        publication_type = cleaned_data.get('publication_type')
        journal = cleaned_data.get('journal')
        conference = cleaned_data.get('conference')
        
        if publication_type == 'journal_article' and not journal:
            self.add_error('journal', 'Для статьи в журнале необходимо указать журнал')
        elif publication_type == 'conference_paper' and not conference:
            self.add_error('conference', 'Для доклада на конференции необходимо указать конференцию')
        
        return cleaned_data


class PublicationFilterForm(forms.Form):
    title = forms.CharField(required=False, label='Название')
    authors = forms.ModelMultipleChoiceField(
        queryset=None,
        required=False,
        label='Авторы',
        widget=forms.SelectMultiple(attrs={'class': 'form-select'})
    )
    year_from = forms.IntegerField(
        required=False,
        label='Год от',
        min_value=1900,
        max_value=2100
    )
    year_to = forms.IntegerField(
        required=False,
        label='Год до',
        min_value=1900,
        max_value=2100
    )
    status = forms.MultipleChoiceField(
        choices=Publication.Status.choices,
        required=False,
        label='Статус',
        widget=forms.SelectMultiple(attrs={'class': 'form-select'})
    )
    publication_type = forms.MultipleChoiceField(
        choices=Publication.PublicationType.choices,
        required=False,
        label='Тип публикации',
        widget=forms.SelectMultiple(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        self.fields['authors'].queryset = User.objects.all()