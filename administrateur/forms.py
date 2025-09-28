from django import forms
from django.contrib.auth import get_user_model
from bd.models import Enseignant, Apprenant, Parent, Classe, Note, Cours, Niveau, Enseignement

class EnseignantForm(forms.ModelForm):
    """
    Form for creating and updating Enseignant instances.
    Includes fields from Utilisateur and Enseignant-specific fields.
    """
    class Meta:
        model = Enseignant
        fields = ['nom', 'prenom', 'email', 'sexe', 'telephone', 'specialite', 'grade', 'etat_du_compte', 'affiche_utilisateur']
        widgets = {
            'sexe': forms.Select(choices=get_user_model().SEXE_CHOICES),
            'etat_du_compte': forms.Select(choices=get_user_model().ETAT_CHOICES),
            'email': forms.EmailInput(),
            'telephone': forms.TextInput(attrs={'placeholder': 'ex: +1234567890'}),
            'affiche_utilisateur': forms.CheckboxInput(),
            'specialite': forms.TextInput(attrs={'placeholder': 'ex: Mathématiques'}),
            'grade': forms.TextInput(attrs={'placeholder': 'ex: Professeur'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].required = True
        self.fields['prenom'].required = True
        self.fields['email'].required = True

    def save(self, commit=True):
        enseignant = super().save(commit=False)
        enseignant.role = get_user_model().ROLE_ENSEIGNANT
        if commit:
            enseignant.set_password('default123')  # Default password, adjust as needed
            enseignant.save()
        return enseignant

class ApprenantForm(forms.ModelForm):
    """
    Form for creating and updating Apprenant instances.
    Includes fields from Utilisateur and Apprenant-specific fields.
    """
    class Meta:
        model = Apprenant
        fields = ['nom', 'prenom', 'email', 'sexe', 'telephone', 'matricule', 'idparent', 'classe', 'adresse', 'moyenne_generale', 'etat_du_compte', 'affiche_utilisateur']
        widgets = {
            'sexe': forms.Select(choices=get_user_model().SEXE_CHOICES),
            'etat_du_compte': forms.Select(choices=get_user_model().ETAT_CHOICES),
            'email': forms.EmailInput(),
            'telephone': forms.TextInput(attrs={'placeholder': 'ex: +1234567890'}),
            'idparent': forms.Select(),
            'classe': forms.Select(),
            'moyenne_generale': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '20'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].required = True
        self.fields['prenom'].required = True
        self.fields['email'].required = True
        self.fields['matricule'].required = True
        self.fields['idparent'].required = True
        self.fields['idparent'].queryset = Parent.objects.filter(etat_du_compte=get_user_model().ETAT_ACTIF)
        self.fields['classe'].queryset = Classe.objects.all()
        self.fields['classe'].required = False  # Nullable in model
        self.fields['moyenne_generale'].required = False  # Nullable in model

    def save(self, commit=True):
        apprenant = super().save(commit=False)
        apprenant.role = get_user_model().ROLE_APPRENANT
        if commit:
            apprenant.set_password('default123')  # Default password, adjust as needed
            apprenant.save()
        return apprenant

class NoteForm(forms.ModelForm):
    """
    Form for teachers to assign grades to students.
    Restricts cours and apprenant to those associated with the teacher's Enseignement.
    """
    class Meta:
        model = Note
        fields = ['apprenant', 'cours', 'valeur', 'type_evaluation']
        widgets = {
            'apprenant': forms.Select(),
            'cours': forms.Select(),
            'valeur': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'max': '20'}),
            'type_evaluation': forms.Select(choices=Note.TYPE_CHOICES),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.role == get_user_model().ROLE_ENSEIGNANT:
            # Restrict courses to those taught by the teacher
            self.fields['cours'].queryset = Cours.objects.filter(
                enseignements__enseignant=user
            ).distinct()
            # Restrict students to those in the teacher's classes
            self.fields['apprenant'].queryset = Apprenant.objects.filter(
                classe__enseignements__enseignant=user
            ).distinct()
        self.fields['valeur'].required = True
        self.fields['type_evaluation'].required = True


class ClasseForm(forms.ModelForm):
    """
    Form for creating and updating Classe instances.
    """
    class Meta:
        model = Classe
        fields = ['code', 'nom', 'niveau', 'effectif']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'ex: 3A'}),
            'nom': forms.TextInput(attrs={'placeholder': 'ex: 3ème A'}),
            'niveau': forms.Select(),
            'effectif': forms.NumberInput(attrs={'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['code'].required = True
        self.fields['nom'].required = True
        self.fields['niveau'].required = True
        self.fields['niveau'].queryset = Niveau.objects.all()


class AssignTeacherForm(forms.ModelForm):
    """
    Form for assigning a teacher to a class and course.
    """
    class Meta:
        model = Enseignement
        fields = ['enseignant', 'classe', 'cours', 'annee_scolaire']
        widgets = {
            'enseignant': forms.Select(),
            'classe': forms.Select(),
            'cours': forms.Select(),
            'annee_scolaire': forms.TextInput(attrs={'placeholder': 'ex: 2023-2024'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['enseignant'].required = True
        self.fields['classe'].required = True
        self.fields['cours'].required = True
        self.fields['enseignant'].queryset = Enseignant.objects.filter(etat_du_compte=get_user_model().ETAT_ACTIF)
        self.fields['classe'].queryset = Classe.objects.all()
        self.fields['cours'].queryset = Cours.objects.all()


class AssignStudentForm(forms.Form):
    """
    Form for assigning a student to a class.
    """
    apprenant = forms.ModelChoiceField(
        queryset=Apprenant.objects.all(),
        widget=forms.Select(),
        required=True,
        empty_label="Sélectionner un apprenant"
    )
    classe = forms.ModelChoiceField(
        queryset=Classe.objects.all(),
        widget=forms.Select(),
        required=True,
        empty_label="Sélectionner une classe"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['apprenant'].queryset = Apprenant.objects.filter(etat_du_compte=get_user_model().ETAT_ACTIF)
        self.fields['classe'].queryset = Classe.objects.all()