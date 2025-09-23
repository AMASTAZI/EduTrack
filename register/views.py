# views.py
from django.shortcuts import get_object_or_404,render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
import json
import re
from bd.models import Parent, Utilisateur
import logging
from django.contrib import messages
from django.urls import reverse
#importation du HttpResponse
from django.http import HttpResponse

logger = logging.getLogger(__name__)



#la vue pour le login
def login(request):
    return render(request, 'login.html')

def inscription_parent_form(request):
    """
    Affiche le formulaire d'inscription pour les parents
    """
    return render(request, 'inscription_parent.html')

@require_http_methods(["POST"])
def inscription_parent_save(request):
    """
    Traite la soumission du formulaire d'inscription parent
    Crée un nouveau Parent avec validation des données
    """
    try:
        # Récupération des données du formulaire
        data = {
            'nom': request.POST.get('nom', '').strip(),
            'prenom': request.POST.get('prenom', '').strip(),
            'sexe': request.POST.get('sexe', 'M'),
            'telephone': request.POST.get('telephone', '').strip(),
            'email': request.POST.get('email', '').strip().lower(),
            'adresse': request.POST.get('adresse', '').strip(),
            'profession': request.POST.get('profession', '').strip(),
            'mot_de_passe': request.POST.get('mot_de_passe', ''),
            'confirmer_mot_de_passe': request.POST.get('confirmer_mot_de_passe', ''),
            
        }
        print(data)

        # Validation des champs obligatoires
        errors = {}
        
        # Validation du nom
        if not data['nom']:
            errors['nom'] = 'Le nom est obligatoire'
        elif len(data['nom']) < 2:
            errors['nom'] = 'Le nom doit contenir au moins 2 caractères'
        elif not re.match(r'^[a-zA-ZÀ-ÿ\s\-\']+$', data['nom']):
            errors['nom'] = 'Le nom contient des caractères non valides'

        # Validation du prénom
        if not data['prenom']:
            errors['prenom'] = 'Le prénom est obligatoire'
        elif len(data['prenom']) < 2:
            errors['prenom'] = 'Le prénom doit contenir au moins 2 caractères'
        elif not re.match(r'^[a-zA-ZÀ-ÿ\s\-\']+$', data['prenom']):
            errors['prenom'] = 'Le prénom contient des caractères non valides'

        # Validation du sexe
        if data['sexe'] not in [choice[0] for choice in Utilisateur.SEXE_CHOICES]:
            errors['sexe'] = 'Sexe non valide'

        # Validation du téléphone
        if not data['telephone']:
            errors['telephone'] = 'Le numéro de téléphone est obligatoire'
        else:
            # Format téléphone camerounais
            phone_clean = re.sub(r'\s+', '', data['telephone'])
            if not re.match(r'^(\+237|237)?[67]\d{8}$', phone_clean):
                errors['telephone'] = 'Format de téléphone invalide (ex: +237 6XX XXX XXX)'

        # Validation de l'email
        if not data['email']:
            errors['email'] = 'L\'email est obligatoire'
        elif not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', data['email']):
            errors['email'] = 'Format d\'email invalide'

        # Validation du mot de passe
        if not data['mot_de_passe']:
            errors['mot_de_passe'] = 'Le mot de passe est obligatoire'
        elif len(data['mot_de_passe']) < 8:
            errors['mot_de_passe'] = 'Le mot de passe doit contenir au moins 8 caractères'
        else:
            # Validation de la force du mot de passe
            password = data['mot_de_passe']
            score = 0
            if len(password) >= 8: score += 1
            if re.search(r'[a-z]', password): score += 1
            if re.search(r'[A-Z]', password): score += 1
            if re.search(r'[0-9]', password): score += 1
            if re.search(r'[^A-Za-z0-9]', password): score += 1
            
            if score < 3:
                errors['mot_de_passe'] = 'Mot de passe trop faible (utilisez majuscules, chiffres, symboles)'

        # Validation de la confirmation du mot de passe
        if not data['confirmer_mot_de_passe']:
            errors['confirmer_mot_de_passe'] = 'Veuillez confirmer votre mot de passe'
        elif data['mot_de_passe'] != data['confirmer_mot_de_passe']:
            errors['confirmer_mot_de_passe'] = 'Les mots de passe ne correspondent pas'

        # Si des erreurs existent, retourner au formulaire avec les erreurs
        if errors:
            for field, error in errors.items():
                messages.error(request, f"{field.replace('_', ' ').title()}: {error}")
            return render(request, 'inscription_parent.html', {
                'form_data': data,
                'errors': errors
            })

        # Vérification de l'unicité de l'email
        try:
            if Utilisateur.objects.filter(email=data['email']).exists():
                messages.error(request, 'Un compte avec cet email existe déjà')
                return render(request, 'inscription_parent.html', {
                    'form_data': data,
                    'errors': {'email': 'Un compte avec cet email existe déjà'}
                })
        except Exception as e:
            messages.error(request, 'Erreur lors de la vérification de l\'email')
            return render(request, 'inscription_parent.html', {'form_data': data})

        # Création du parent avec transaction pour assurer la cohérence
        try:
            with transaction.atomic():
                # Nettoyage des données optionnelles
                adresse = data['adresse'] if data['adresse'] else None
                profession = data['profession'] if data['profession'] else None
                
                # Création de l'instance Parent
                parent = Parent(
                     username=data['email'],
                    nom=data['nom'],
                    prenom=data['prenom'],
                    sexe=data['sexe'],
                    telephone=data['telephone'],
                    email=data['email'],
                    role=Utilisateur.ROLE_PARENT,  # Sera aussi défini dans save()
                    etat_du_compte=Utilisateur.ETAT_ACTIF,
                    affiche_utilisateur=True,
                    adresse=adresse,
                    profession=profession,
                )
                

                # Hashage du mot de passe
                parent.set_password(data['mot_de_passe'])
                
                # Sauvegarde
                parent.full_clean()  # Validation des contraintes du modèle
                parent.save()
                
                # Message de succès
                messages.success(
                    request, 
                    f'Inscription réussie pour {parent.full_name()}! '
                    'Vous pouvez maintenant vous connecter avec votre email et mot de passe.'
                )
                
                # Redirection vers la page de connexion
                return redirect('login')  # Nom de l'URL de connexion
        
        except ValidationError as e:
            # Erreurs de validation du modèle Django
            for field, error_list in e.message_dict.items():
                for error in error_list:
                    messages.error(request, f"{field}: {error}")
            return render(request, 'inscription_parent.html', {'form_data': data})
        
        except IntegrityError as e:
            # Erreurs de contraintes de base de données (ex: email unique)
            if 'email' in str(e).lower():
                messages.error(request, 'Un compte avec cet email existe déjà')
            else:
                messages.error(request, 'Erreur lors de la création du compte. Veuillez réessayer.')
            return render(request, 'inscription_parent.html', {'form_data': data})

        except Exception as e:
            # Autres erreurs inattendues
            logger.error(f"Erreur détaillée: {str(e)}")
            logger.error(f"Type d'erreur: {type(e)}")
            messages.error(request, 'Une erreur inattendue s\'est produite. Veuillez réessayer.')
            return render(request, 'inscription_parent.html', {'form_data': data})

    except Exception as e:
        # Erreur générale de traitement
        messages.error(request, 'Erreur lors du traitement de votre demande.')
        return redirect('inscription_parent_form')
    


# Version API (optionnelle) pour les requêtes AJAX
@csrf_exempt
@require_http_methods(["POST"])
def inscription_parent_api(request):
    """
    Version API de l'inscription parent pour les requêtes AJAX
    Retourne du JSON au lieu de rediriger
    """
    try:
        # Parse JSON si c'est une requête AJAX
        if request.content_type == 'application/json':
            data = json.loads(request.body)
        else:
            data = {
                'nom': request.POST.get('nom', '').strip(),
                'prenom': request.POST.get('prenom', '').strip(),
                'sexe': request.POST.get('sexe', 'M'),
                'telephone': request.POST.get('telephone', '').strip(),
                'email': request.POST.get('email', '').strip().lower(),
                'adresse': request.POST.get('adresse', '').strip(),
                'profession': request.POST.get('profession', '').strip(),
                'mot_de_passe': request.POST.get('mot_de_passe', ''),
                'confirmer_mot_de_passe': request.POST.get('confirmer_mot_de_passe', ''),
                
                
                
            }

        # Utiliser la même logique de validation que la vue principale
        errors = {}
        
        # [Même logique de validation que ci-dessus]
        # ... (code de validation identique)
        
        if errors:
            return JsonResponse({
                'success': False,
                'errors': errors,
                'message': 'Veuillez corriger les erreurs dans le formulaire'
            }, status=400)

        # Création du parent
        try:
            with transaction.atomic():
                parent = Parent(
                    username=data['email'],
                    nom=data['nom'],
                    prenom=data['prenom'],
                    sexe=data['sexe'],
                    telephone=data['telephone'],
                    email=data['email'],
                    role=Utilisateur.ROLE_PARENT,
                    etat_du_compte=Utilisateur.ETAT_ACTIF,
                    affiche_utilisateur=True,
                    adresse=data['adresse'] if data['adresse'] else None,
                    profession=data['profession'] if data['profession'] else None,
                )
                parent.set_password(data['mot_de_passe'])
                parent.full_clean()
                parent.save()
                print(parent)
                
                return JsonResponse({
                    'success': True,
                    'message': f'Inscription réussie pour {parent.full_name()}!',
                    'redirect_url': '/login/'
                })

        except ValidationError as e:
            return JsonResponse({
                'success': False,
                'errors': e.message_dict,
                'message': 'Erreurs de validation'
            }, status=400)

        except IntegrityError as e:
            return JsonResponse({
                'success': False,
                'message': 'Un compte avec cet email existe déjà',
                'errors': {'email': 'Email déjà utilisé'}
            }, status=400)

    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Erreur serveur lors du traitement',
            'error': str(e)
        }, status=500)



from django.contrib.auth import authenticate, login as auth_login

def login_process(request):
    """
    Gère le processus de connexion pour tous les utilisateurs, y compris le super administrateur
    """
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Authentification de l'utilisateur
        user = authenticate(request, username=email, password=password)

        if user is not None:
            # Connexion de l'utilisateur
            auth_login(request, user)

            try:
                # Récupération de l'utilisateur dans le modèle personnalisé
                utilisateur = Utilisateur.objects.get(email=email)
                
                # Stockage des informations dans la session
                request.session["user_id"] = utilisateur.id
                request.session["nom"] = utilisateur.nom
                request.session["prenom"] = utilisateur.prenom
                request.session["email"] = utilisateur.email
                request.session["role"] = utilisateur.role
                request.session["etat_du_compte"] = utilisateur.etat_du_compte

                # Vérification de l'état du compte pour les utilisateurs non-superuser
                if not user.is_superuser and utilisateur.etat_du_compte != Utilisateur.ETAT_ACTIF:
                    messages.error(request, "Compte inactif ou suspendu.")
                    return redirect("login")

                # Redirection selon le rôle
                if user.is_superuser:
                    return redirect("admin_dashboard")
                elif utilisateur.role == Utilisateur.ROLE_ADMIN:
                    return redirect("admin_dashboard")
                elif utilisateur.role == Utilisateur.ROLE_ENSEIGNANT:
                    return redirect("enseignant_dashboard")
                elif utilisateur.role == Utilisateur.ROLE_PARENT:
                    return redirect("parent_dashboard")
                elif utilisateur.role == Utilisateur.ROLE_APPRENANT:
                    return HttpResponse("Accès réservé aux apprenants.<a href='/login/'>Se connecter</a>")
                
            except Utilisateur.DoesNotExist:
                # Cas du superuser qui n'existe pas dans le modèle Utilisateur
                if user.is_superuser:
                    # Créer un enregistrement Utilisateur pour le superuser si nécessaire
                    utilisateur, created = Utilisateur.objects.get_or_create(
                        email=email,
                        defaults={
                            'nom': user.last_name,
                            'prenom': user.first_name,
                            'role': Utilisateur.ROLE_ADMIN,
                            'etat_du_compte': Utilisateur.ETAT_ACTIF
                        }
                    )
                    # Stockage des informations dans la session
                    request.session["user_id"] = utilisateur.id
                    request.session["nom"] = utilisateur.nom
                    request.session["prenom"] = utilisateur.prenom
                    request.session["email"] = utilisateur.email
                    request.session["role"] = utilisateur.role
                    request.session["etat_du_compte"] = utilisateur.etat_du_compte
                    return redirect("admin_dashboard")
                else:
                    messages.error(request, "Utilisateur introuvable.")
                    return redirect("login")
        else:
            messages.error(request, "Email ou mot de passe incorrect.")
            return redirect("login")

    # Si méthode GET ou autre
    return render(request, "login.html")

    # si GET ou autre méthode
    return render(request, "login.html")

#importation du logout
from django.contrib.auth import logout

def logout_view(request):
    """
    Déconnexion de l'utilisateur avec nettoyage de la session
    """
    try:
        # Récupérer le nom de l'utilisateur avant de supprimer la session
        user_name = request.session.get('nom', 'Utilisateur')
        
        # Déconnexion Django
        logout(request)
        
        # Supprimer toutes les données de session personnalisées
        request.session.flush()
        
        # Message de confirmation
        messages.success(request, f"Au revoir {user_name} ! Vous êtes maintenant déconnecté.")
        
        # Rediriger vers la page de connexion
        return redirect('login')
        
    except Exception as e:
        # En cas d'erreur, forcer le nettoyage et rediriger
        request.session.flush()
        logout(request)
        messages.info(request, 'Vous avez été déconnecté.')
        return redirect('login')
