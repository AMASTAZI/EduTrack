
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator

# ---------------------------
# Modèle de base : Utilisateur
# ---------------------------
class Utilisateur(AbstractUser):
    """
    Classe de base pour tous les profils utilisateurs.
    Contient tous les attributs communs : id, nom, prenom, sexe, telephone, email,
    mot_de_passe, role, etat_du_compte, affiche_utilisateur.
    (Multi-table inheritance : les sous-classes héritent et ont leur propre table.)
    """

    # constantes / choix
    SEXE_M = "M"
    SEXE_F = "F"
    SEXE_O = "O"
    SEXE_CHOICES = [
        (SEXE_M, "Masculin"),
        (SEXE_F, "Féminin"),
        (SEXE_O, "Autre"),
    ]

    ROLE_ADMIN = "ADMIN"
    ROLE_ENSEIGNANT = "ENSEIGNANT"
    ROLE_PARENT = "PARENT"
    ROLE_APPRENANT = "APPRENANT"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "Administrateur"),
        (ROLE_ENSEIGNANT, "Enseignant"),
        (ROLE_PARENT, "Parent"),
        (ROLE_APPRENANT, "Apprenant"),
    ]

    ETAT_ACTIF = "ACTIF"
    ETAT_INACTIF = "INACTIF"
    ETAT_SUSPENDU = "SUSPENDU"
    ETAT_CHOICES = [
        (ETAT_ACTIF, "Actif"),
        (ETAT_INACTIF, "Inactif"),
        (ETAT_SUSPENDU, "Suspendu"),
    ]

    # attributs communs
    # id : créé automatiquement par Django (AutoField primary_key=True)
    nom = models.CharField(max_length=150, help_text="Nom de l'utilisateur")
    prenom = models.CharField(max_length=150, help_text="Prénom de l'utilisateur")
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES, blank=True, null=True)
    telephone = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_APPRENANT)
    etat_du_compte = models.CharField(max_length=20, choices=ETAT_CHOICES, default=ETAT_ACTIF)
    affiche_utilisateur = models.BooleanField(default=True, help_text="Afficher le profil dans l'annuaire")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_role_display()})"

    def full_name(self):
        return f"{self.nom} {self.prenom}"
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom', 'username']

# ---------------------------
# Sous-classes (héritent de Utilisateur)
# ---------------------------
class Administrateur(Utilisateur):
    """
    Profil Administrateur. Hérite de Utilisateur.
    Pas d'attributs spécifiques obligatoires dans la demande, mais on peut ajouter des champs
    utiles (ici telephone est déjà dans Utilisateur).
    """
    # Exemple : champ additionnel (facultatif)
    fonction = models.CharField(max_length=120, blank=True, null=True)

    def save(self, *args, **kwargs):
        # s'assurer du role
        self.role = self.ROLE_ADMIN
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Administrateur"
        verbose_name_plural = "Administrateurs"


class Enseignant(Utilisateur):
    """
    Profil Enseignant. Hérite de Utilisateur.
    Ne duplique pas les champs communs (nom, prenom, telephone, ...).
    """
    specialite = models.CharField(max_length=150, blank=True, null=True)
    grade = models.CharField(max_length=120, blank=True, null=True)

    def save(self, *args, **kwargs):
        self.role = self.ROLE_ENSEIGNANT
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Enseignant"
        verbose_name_plural = "Enseignants"


class Parent(Utilisateur):
    """
    Profil Parent. Hérite de Utilisateur.
    Champs spécifiques (adresse, profession) sont définis ici ; telephone/email proviennent de Utilisateur.
    """
    adresse = models.CharField(max_length=255, blank=True, null=True)
    profession = models.CharField(max_length=120, blank=True, null=True)

    def save(self, *args, **kwargs):
        self.role = self.ROLE_PARENT
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Parent"
        verbose_name_plural = "Parents"


# ---------------------------
# Objets scolaires et relations
# ---------------------------
class Niveau(models.Model):
    """
    Niveau scolaire (ex : 3e, Terminale).
    Une classe appartient à un niveau ; un niveau peut avoir plusieurs classes.
    """
    libelle = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.libelle


class Classe(models.Model):
    """
    Classe (ex : 3e A).
    - many-to-many avec Enseignant via la table d'association Enseignement.
    - contient plusieurs Apprenants (OneToMany).
    """
    code = models.CharField(max_length=30, unique=True)  # ex: "3A"
    nom = models.CharField(max_length=120)               # ex: "3ème A"
    niveau = models.ForeignKey(Niveau, on_delete=models.PROTECT, related_name="classes")
    effectif = models.PositiveIntegerField(default=0)

    # relation many-to-many vers la sous-classe Enseignant, contextualisée par Enseignement
    enseignants = models.ManyToManyField(
        'Enseignant',
        through='Enseignement',
        related_name='classes',
        blank=True
    )

    def __str__(self):
        return f"{self.code} - {self.nom}"


class Cours(models.Model):
    """
    Cours / Matière rattachée à une classe.
    - Une classe a plusieurs cours (1..*).
    - Un cours peut être enseigné par plusieurs enseignants (via Enseignement).
    """
    intitule = models.CharField(max_length=150)
    coefficient = models.DecimalField(max_digits=4, decimal_places=2, default=1.0,
                                      validators=[MinValueValidator(0)])
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='cours')

    def __str__(self):
        return f"{self.intitule} ({self.classe.code})"


class Enseignement(models.Model):
    """
    Table d'association : quel enseignant enseigne quel cours dans quelle classe.
    Modélise la relation many-to-many Enseignant <-> Classe, contextualisée par Cours.
    Multiplicité : un (enseignant, classe, cours) unique pour éviter les doublons.
    """
    enseignant = models.ForeignKey(Enseignant, on_delete=models.CASCADE, related_name='enseignements')
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='enseignements')
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='enseignements')
    annee_scolaire = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        unique_together = ('enseignant', 'classe', 'cours')
        verbose_name = "Enseignement"
        verbose_name_plural = "Enseignements"

    def __str__(self):
        return f"{self.enseignant.full_name()} -> {self.cours.intitule} [{self.classe.code}]"


# ---------------------------
# Apprenant (hérite de Utilisateur)
# ---------------------------
class Apprenant(Utilisateur):
    """
    Apprenant / Élève.
    - Hérite des champs communs dans Utilisateur.
    - Relation : chaque Apprenant est rattaché à UN Parent (ForeignKey non-null -> 1 parent par élève).
    - Relation : chaque Apprenant appartient à UNE Classe (nullable si non affecté).
    - L'apprenant a plusieurs Notes, Absences, Paiements, etc.
    """
    matricule = models.CharField(max_length=50, unique=True)
    idparent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name='enfants',
                               help_text="Parent unique auquel l'apprenant est rattaché (contrainte métier).")
    classe = models.ForeignKey(Classe, on_delete=models.SET_NULL, null=True, blank=True, related_name='apprenants')
    adresse = models.CharField(max_length=255, blank=True, null=True)
    moyenne_generale = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.role = self.ROLE_APPRENANT
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.matricule} - {self.full_name()}"


# ---------------------------
# Évaluations / présence / paiements
# ---------------------------
class Note(models.Model):
    """
    Note d'un apprenant pour un cours donné.
    Multiplicités : Apprenant (1) <- Note (n) -> Cours (1)
    """
    TYPE_DEVOIR = "DEVOIR"
    TYPE_EXAMEN = "EXAMEN"
    TYPE_CONTROLE = "CONTROLE"
    TYPE_CHOICES = [
        (TYPE_DEVOIR, "Devoir"),
        (TYPE_EXAMEN, "Examen"),
        (TYPE_CONTROLE, "Contrôle"),
    ]

    apprenant = models.ForeignKey(Apprenant, on_delete=models.CASCADE, related_name='notes')
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='notes')
    valeur = models.DecimalField(max_digits=5, decimal_places=2)
    type_evaluation = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_DEVOIR)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.apprenant.matricule} - {self.cours.intitule}: {self.valeur}"


class Absence(models.Model):
    """
    Enregistrement d'une absence d'un apprenant à un cours / date donnée.
    Multiplicité : Apprenant (1) <- Absence (n)
    """
    apprenant = models.ForeignKey(Apprenant, on_delete=models.CASCADE, related_name='absences')
    cours = models.ForeignKey(Cours, on_delete=models.SET_NULL, null=True, related_name='absences')
    date = models.DateField()
    motif = models.CharField(max_length=255, blank=True, null=True)
    justifiee = models.BooleanField(default=False)

    def __str__(self):
        return f"Absence {self.apprenant.matricule} - {self.date} ({'justifiée' if self.justifiee else 'non justifiée'})"


class Paiement(models.Model):
    """
    Paiement effectué par un Parent pour un Apprenant (frais, pension, etc.)
    Multiplicité :
      - Parent (1) <- Paiement (n)
      - Apprenant (1) <- Paiement (n)
    """
    MODE_MOMO = "MOMO"
    MODE_OM = "OM"
    MODE_VIREMENT = "VIREMENT"
    MODE_ESPECE = "ESPECE"
    MODE_CHOICES = [
        (MODE_MOMO, "Mobile Money"),
        (MODE_OM, "Orange Money"),
        (MODE_VIREMENT, "Virement bancaire"),
        (MODE_ESPECE, "Espèce"),
    ]

    STATUT_ATTENTE = "EN_ATTENTE"
    STATUT_EFFECTUE = "EFFECTUE"
    STATUT_ECHOUÉ = "ECHOUÉ"
    STATUT_CHOICES = [
        (STATUT_ATTENTE, "En attente"),
        (STATUT_EFFECTUE, "Effectué"),
        (STATUT_ECHOUÉ, "Échoué"),
    ]

    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name='paiements')
    apprenant = models.ForeignKey(Apprenant, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    date_paiement = models.DateTimeField(auto_now_add=True)
    mode_paiement = models.CharField(max_length=20, choices=MODE_CHOICES)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default=STATUT_ATTENTE)
    reference = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Paiement #{self.id} - {self.apprenant.matricule} - {self.montant} ({self.get_statut_display()})"


# ---------------------------
# Optionnel : annonce & rapports
# ---------------------------
class Annonce(models.Model):
    """
    Annonces publiées par un administrateur.
    """
    administrateur = models.ForeignKey(Administrateur, on_delete=models.SET_NULL, null=True, related_name='annonces')
    contenu = models.TextField()
    date_publication = models.DateTimeField(auto_now_add=True)
    titre = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"Annonce: {self.titre or self.contenu[:40]}"

from django.db import models

class Bulletin(models.Model):
    apprenant = models.ForeignKey(
        "Apprenant",
        on_delete=models.CASCADE,
        related_name="bulletins"
    )
    classe = models.ForeignKey(
        "Classe",
        on_delete=models.CASCADE,
        related_name="bulletins"
    )
    annee_scolaire = models.CharField(max_length=20)  # Exemple : "2024-2025"
    moyenne_generale = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fichier_pdf = models.FileField(upload_to="bulletins/", blank=True, null=True)  # lien vers fichier exporté
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bulletin - {self.apprenant.nom} {self.apprenant.prenom} ({self.classe.nom}, {self.annee_scolaire})"