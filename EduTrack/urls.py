
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('enseignant/', include('enseignant.urls')),
    path('apprenant', include('apprenant.urls')),
    path('parents/', include('parents.urls')),
    path('bd/', include('bd.urls')),
    path('enseignant/', include('enseignant.urls')),
    path('register/', include('register.urls')),
    path('', include('visiteur.urls')),
]
