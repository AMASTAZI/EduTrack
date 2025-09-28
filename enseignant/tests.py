from django.test import TestCase

# Create your tests here.
from bd.models import Classe, Apprenant

classe = Classe.objects.get(code="6A")  # ou l'ID approprié
apprenants = Apprenant.objects.filter(classe=classe)
print(f"Apprenants dans {classe.code}: {apprenants.count()}")
for a in apprenants:
    print(f"- {a.nom} {a.prenom} (ID: {a.id})")