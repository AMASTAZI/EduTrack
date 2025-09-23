# urls.py (dans votre app)
from django.urls import path
from . import views

urlpatterns = [
    # Formulaire d'inscription parent (GET)
    path('inscription_parent_form/', views.inscription_parent_form, name='inscription_parent_form'),
    
    # Traitement de l'inscription parent (POST)
    path('inscription_parent/save/', views.inscription_parent_save, name='inscription_parent_save'),
    
    # Version API pour AJAX (optionnel)
    path('api/inscription-parent/', views.inscription_parent_api, name='inscription_parent_api'),
    
    # URL de connexion (à adapter selon votre configuration)
    path('login/', views.login, name='login'),
    path('login_process/', views.login_process,name='login_process'),
    path('logout_view/',views.logout_view,name='logout')
    

]