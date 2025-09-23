# urls.py (partie enseignant)
from django.urls import path
from . import  views

urlpatterns = [
    path('enseignant/dashboard/', views.enseignant_dashboard, name='enseignant_dashboard'),
    path('enseignant/saisir-notes/', views.saisir_notes, name='enseignant_saisir_notes'),
    path('enseignant/enregistrer-absences/', views.enregistrer_absences, name='enseignant_enregistrer_absences'),
    path('enseignant/gerer-classes/', views.gerer_classes, name='enseignant_gerer_classes'),
    # exemples pour détail/édition de classe si besoin :
    # path('classe/<int:pk>/', views.classe_detail, name='classe_detail'),
    # path('classe/<int:pk>/edit/', views.classe_edit, name='classe_edit'),
]
