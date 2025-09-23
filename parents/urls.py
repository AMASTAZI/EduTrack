from django.urls import path
from . import views


urlpatterns = [
    path('parent/dashboard/', views.parent_dashboard, name='parent_dashboard'),
    path('parent/profil/', views.profil_parent, name='profil_parent'),
    path('parent/enfants/', views.liste_enfants, name='liste_enfants'),
    path('parent/suivi/', views.suivi_notes_absences, name='suivi_notes_absences'),
    path('parent/notes/<int:enfant_id>/', views.notes_enfant, name='notes_enfant'),
    path('parent/absences/<int:enfant_id>/', views.absences_enfant, name='absences_enfant'),
    path('parent/paiements/', views.paiements, name='paiements'),
    path('parent/messagerie/', views.messagerie, name='messagerie'),
    path('parent/notifications/', views.notifications, name='notifications'),
    path('parent/update-profil/', views.profil_parent, name='update_profil_parent'),
    
]