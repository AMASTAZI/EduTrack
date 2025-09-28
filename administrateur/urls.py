# Corrections et ajouts pour urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # -------------------- GESTION CLASSES --------------------
    path("classes/", views.admin_gestion_classes, name="admin_gestion_classes"),
    path("classes/create/", views.admin_create_classe, name="admin_create_classe"),
    path("classes/<int:pk>/edit/", views.admin_edit_classe, name="admin_edit_classe"),
    path("classes/<int:pk>/delete/", views.admin_delete_classe, name="admin_delete_classe"),
    path("classes/<int:pk>/affecter-enseignants/", views.admin_affecter_enseignants, name="admin_affecter_enseignants"),
    
    # Bulletins
    path('bulletins/', views.admin_generation_bulletins, name='admin_generation_bulletins'),
    path('bulletins/generate/', views.admin_generate_bulletins, name='admin_generate_bulletins'),

    # Paiements
    path('paiements/', views.admin_suivi_paiements, name='admin_suivi_paiements'),
    path('paiements/<int:pk>/validate/', views.admin_validate_paiement, name='admin_validate_paiement'),
    path('paiements/<int:pk>/relance/', views.admin_send_relance, name='admin_send_relance'),

    # -------------------- GESTION UTILISATEURS --------------------
    path("utilisateurs/", views.admin_gestion_utilisateurs, name="admin_gestion_utilisateurs"),
    
    # Création d'utilisateurs
    path('utilisateurs/create/', views.admin_create_user, name='admin_create_user'),
    
    # Apprenants
    path("utilisateurs/apprenant/create/", views.admin_create_apprenant, name="admin_create_apprenant"),
    path("utilisateurs/apprenant/<int:pk>/edit/", views.admin_edit_user, name="admin_edit_user"),
    path("utilisateurs/apprenant/<int:pk>/delete/", views.admin_delete_user, name="admin_delete_user"),
    path("utilisateurs/apprenant/<int:pk>/toggle/", views.admin_toggle_user, name="admin_toggle_user"),
    # CORRECTION: Ajouter l'URL manquante pour assign-parent
    path("utilisateurs/apprenant/<int:pk>/assign-parent/", views.admin_assign_parent, name="admin_assign_parent"),
    path("utilisateurs/apprenant/<int:pk>/assign-classe/", views.admin_assign_classe_apprenant, name="admin_assign_classe_apprenant"),
    # AJOUT: URL pour l'assignation AJAX de classe
    path("utilisateurs/apprenant/<int:pk>/assign-classe-ajax/", views.admin_assign_classe_ajax, name="admin_assign_classe_ajax"),

    # Enseignants
    path("utilisateurs/enseignant/create/", views.admin_create_enseignant, name="admin_create_enseignant"),
    path("utilisateurs/enseignant/<int:pk>/edit/", views.admin_edit_user, name="admin_edit_user"),
    path("utilisateurs/enseignant/<int:pk>/delete/", views.admin_delete_user, name="admin_delete_user"),
    path("utilisateurs/enseignant/<int:pk>/toggle/", views.admin_toggle_user, name="admin_toggle_user"),
    # AJOUT: URL pour assigner des classes aux enseignants
    path("utilisateurs/enseignant/<int:pk>/assign-classe/", views.admin_assign_classe, name="admin_assign_classe"),

    # Parents (URLs manquantes ajoutées)
    path("utilisateurs/parent/create/", views.admin_create_user, name="admin_create_parent"),
    path("utilisateurs/parent/<int:pk>/edit/", views.admin_edit_user, name="admin_edit_user"),
    path("utilisateurs/parent/<int:pk>/delete/", views.admin_delete_user, name="admin_delete_user"),
    path("utilisateurs/parent/<int:pk>/toggle/", views.admin_toggle_user, name="admin_toggle_user"),

    # Fonctions génériques pour tous les utilisateurs
    path("utilisateurs/<int:pk>/edit/", views.admin_edit_user, name="admin_edit_user"),
    path("utilisateurs/<int:pk>/delete/", views.admin_delete_user, name="admin_delete_user"),
    path("utilisateurs/<int:pk>/toggle/", views.admin_toggle_user, name="admin_toggle_user"),
    # AJOUT: URL pour réinitialiser le mot de passe
    path("utilisateurs/<int:pk>/reset-password/", views.admin_reset_password, name="admin_reset_password"),

    # Rapports
    path('rapports/', views.admin_rapports_statistiques, name='admin_rapports_statistiques'),
]