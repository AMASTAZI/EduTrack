import json
from django.contrib.auth.views import PasswordResetCompleteView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse

from bd.models import Parent, Utilisateur, Classe, Niveau, Paiement, Bulletin, Apprenant, Enseignant,Enseignement
import enseignant

# Vérif rôle admin / superuser
def is_admin(user):
    """
    Vérifie si l'utilisateur est authentifié et a un rôle d'administrateur
    (superuser ou ROLE_ADMIN)
    """
    return user.is_authenticated and (user.is_superuser or user.role == Utilisateur.ROLE_ADMIN)


# Tableau de bord principal
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    classes = Classe.objects.all()
    niveaux = Niveau.objects.all()
    utilisateurs = Utilisateur.objects.exclude(role=Utilisateur.ROLE_ADMIN)
    paiements = Paiement.objects.all()[:10]
    bulletins = Bulletin.objects.all()[:5]

    # Simuler données statistiques
    assiduite_data = {"labels": ["6eA", "5eB", "4eC"], "values": [92, 88, 75]}
    performance_data = {"labels": ["Trim 1", "Trim 2", "Trim 3"], "values": [12.5, 13.2, 14.0]}

    context = {
        "classes": classes,
        "niveaux": niveaux,
        "utilisateurs": utilisateurs,
        "paiements": paiements,
        "bulletins": bulletins,
        "assiduite_data_json": json.dumps(assiduite_data),
        "performance_data_json": json.dumps(performance_data),
    }
    return render(request, "admin_dashboard.html", context)


# ---------------- GESTION CLASSES ----------------

@login_required
@user_passes_test(is_admin)
def admin_gestion_classes(request):
    classes = Classe.objects.all().prefetch_related('enseignants')
    niveaux = Niveau.objects.all()
    enseignants = Utilisateur.objects.filter(role=Utilisateur.ROLE_ENSEIGNANT).order_by('nom', 'prenom')
    enseignants = Enseignant.objects.prefetch_related("enseignement_set__classe").all()
    context = {
        'classes':classes,
        'niveaux':niveaux,
        'enseignants':enseignants

    }
    return render(request, "gestion_classes.html", context)


@login_required

@user_passes_test(is_admin)
def admin_create_classe(request):
    if request.method == "POST":
        code = request.POST.get("code")
        nom = request.POST.get("nom")
        niveau_id = request.POST.get("niveau_id")
        effectif = request.POST.get("effectif", 0)

        # Validation des champs obligatoires
        if not code or not nom or not niveau_id:
            messages.error(request, "Tous les champs obligatoires doivent être renseignés.")
            return redirect("admin_gestion_classes")

        # Vérifier si le code de classe existe déjà
        if Classe.objects.filter(code=code).exists():
            messages.error(request, f"Une classe avec le code '{code}' existe déjà.")
            return redirect("admin_gestion_classes")

        try:
            # Gérer l'option "Autre"
            if niveau_id == "autre":
                autre_niveau = request.POST.get("autre_niveau")
                if not autre_niveau:
                    messages.error(request, "Veuillez spécifier le nom du nouveau niveau.")
                    return redirect("admin_gestion_classes")
                
                # Vérifier si le niveau existe déjà
                niveau, created = Niveau.objects.get_or_create(
                    libelle=autre_niveau.strip()
                )
                if created:
                    messages.info(request, f"Nouveau niveau '{autre_niveau}' créé.")
            else:
                niveau = get_object_or_404(Niveau, pk=niveau_id)

            # Créer la classe
            classe = Classe.objects.create(
                code=code.strip().upper(),  # Normaliser le code
                nom=nom.strip(),
                niveau=niveau,
                effectif=int(effectif) if effectif else 0
            )
            
            messages.success(request, f"Classe '{classe.code}' créée avec succès.")
            
        except ValueError:
            messages.error(request, "L'effectif doit être un nombre valide.")
        except Exception as e:
            messages.error(request, f"Erreur lors de la création de la classe: {str(e)}")
    
    return redirect("admin_gestion_classes")

@login_required
@user_passes_test(is_admin)
def admin_edit_user(request, pk):
    utilisateur = get_object_or_404(Utilisateur, pk=pk)

    if request.method == "POST":
        utilisateur.nom = request.POST.get("nom")
        utilisateur.prenom = request.POST.get("prenom")
        utilisateur.email = request.POST.get("email")
        utilisateur.telephone = request.POST.get("telephone")
        utilisateur.save()
        messages.success(request, f"Utilisateur {utilisateur.nom} {utilisateur.prenom} modifié avec succès.")
        return redirect("admin_gestion_utilisateurs")

    # Pas de render("edit_user.html"), on revient à la page principale
    return redirect("admin_gestion_utilisateurs")



@login_required
@user_passes_test(is_admin)
def admin_delete_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    
    if request.method == "POST":
        try:
            # Vérifier s'il y a des apprenants dans cette classe
            apprenants_count = classe.apprenant_set.count()
            if apprenants_count > 0:
                messages.warning(request, f"Impossible de supprimer la classe '{classe.code}'. Elle contient {apprenants_count} apprenant(s).")
                return redirect("admin_gestion_classes")
            
            classe_code = classe.code
            classe.delete()
            messages.success(request, f"Classe '{classe_code}' supprimée avec succès.")
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la suppression: {str(e)}")
    
    return redirect("admin_gestion_classes")


@login_required
@user_passes_test(is_admin)
def admin_edit_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    
    if request.method == "POST":
        code = request.POST.get("code")
        nom = request.POST.get("nom")
        niveau_id = request.POST.get("niveau_id")
        effectif = request.POST.get("effectif", 0)

        # Validation des champs obligatoires
        if not code or not nom or not niveau_id:
            messages.error(request, "Tous les champs obligatoires doivent être renseignés.")
            return redirect("admin_gestion_classes")

        # Vérifier si le code existe déjà (sauf pour la classe actuelle)
        if Classe.objects.filter(code=code).exclude(pk=pk).exists():
            messages.error(request, f"Une autre classe avec le code '{code}' existe déjà.")
            return redirect("admin_gestion_classes")

        try:
            # Gérer l'option "Autre"
            if niveau_id == "autre":
                autre_niveau = request.POST.get("autre_niveau")
                if not autre_niveau:
                    messages.error(request, "Veuillez spécifier le nom du nouveau niveau.")
                    return redirect("admin_gestion_classes")
                
                niveau, created = Niveau.objects.get_or_create(
                    libelle=autre_niveau.strip()
                )
                if created:
                    messages.info(request, f"Nouveau niveau '{autre_niveau}' créé.")
            else:
                niveau = get_object_or_404(Niveau, pk=niveau_id)

            # Mettre à jour la classe
            classe.code = code.strip().upper()
            classe.nom = nom.strip()
            classe.niveau = niveau
            classe.effectif = int(effectif) if effectif else 0
            classe.save()
            
            messages.success(request, f"Classe '{classe.code}' mise à jour avec succès.")
            
        except ValueError:
            messages.error(request, "L'effectif doit être un nombre valide.")
        except Exception as e:
            messages.error(request, f"Erreur lors de la mise à jour: {str(e)}")
    
    return redirect("admin_gestion_classes")


# ---------------- BULLETINS ----------------

@login_required
@user_passes_test(is_admin)
def admin_generation_bulletins(request):
    classes = Classe.objects.all()
    bulletins = Bulletin.objects.all()
    return render(request, "generation_bulletins.html", {"classes": classes, "bulletins": bulletins})


@login_required
@user_passes_test(is_admin)
def admin_generate_bulletins(request):
    if request.method == "POST":
        classe_id = request.POST.get("classe_id")
        annee = request.POST.get("annee")
        classe = get_object_or_404(Classe, pk=classe_id)
        # Ici tu intègres ta logique de génération PDF
        Bulletin.objects.create(nom=f"Bulletin_{classe.nom}_{annee}", fichier_url="#")
        messages.success(request, f"Bulletins générés pour la classe {classe.nom} ({annee}).")
    return redirect("admin_generation_bulletins")


# ---------------- PAIEMENTS ----------------

@login_required
@user_passes_test(is_admin)
def admin_suivi_paiements(request):
    paiements = Paiement.objects.all()
    return render(request, "suivi_paiements.html", {"paiements": paiements})

from bd.models import Cours
from django.db.models import Count
from django.db import transaction
@login_required
@user_passes_test(is_admin)
def admin_affecter_enseignants(request, pk):
    """Affecter un ou plusieurs enseignants à une classe avec choix de cours"""
    classe = get_object_or_404(Classe, pk=pk)
    enseignants = Enseignant.objects.all().order_by("nom", "prenom")
    cours = Cours.objects.filter(classe=classe).order_by("intitule")

    if request.method == "POST":
        try:
            with transaction.atomic():
                # Supprimer les anciennes affectations
                Enseignement.objects.filter(classe=classe).delete()

                enseignants_ids = request.POST.getlist("enseignants")
                for enseignant_id in enseignants_ids:
                    cours_id = request.POST.get(f"cours_{enseignant_id}")
                    autre_cours = request.POST.get(f"autre_cours_{enseignant_id}")

                    enseignant = get_object_or_404(Enseignant, pk=enseignant_id)

                    if cours_id == "autre" and autre_cours:
                        cours_obj = Cours.objects.create(
                            intitule=autre_cours,
                            coefficient=1,
                            classe=classe
                        )
                    else:
                        cours_obj = get_object_or_404(Cours, pk=cours_id, classe=classe)

                    Enseignement.objects.create(
                        enseignant=enseignant,
                        classe=classe,
                        cours=cours_obj
                    )

                messages.success(request, f"Affectations mises à jour pour la classe {classe.code}.")
        except Exception as e:
            messages.error(request, f"Erreur lors de l’affectation : {str(e)}")

        # ✅ Retourner sur la page principale de gestion des classes
        return redirect("admin_gestion_classes")

    # ⚡ Cas GET : au lieu de render, on repart aussi vers la liste
    return redirect("admin_gestion_classes")






@login_required
@user_passes_test(is_admin)
def admin_validate_paiement(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    paiement.statut = Paiement.STATUT_EFFECTUE
    paiement.save()
    messages.success(request, "Paiement validé.")
    return redirect("admin_suivi_paiements")


@login_required
@user_passes_test(is_admin)
def admin_send_relance(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    # ici tu peux brancher ton système d'email/SMS
    messages.info(request, f"Relance envoyée au parent {paiement.parent}.")
    return redirect("admin_suivi_paiements")


# ---------------- UTILISATEURS ----------------

@login_required
@user_passes_test(is_admin)
def admin_gestion_utilisateurs(request):
    utilisateurs = Utilisateur.objects.exclude(role=Utilisateur.ROLE_ADMIN)
    return render(request, "gestion_utilisateurs.html", {"utilisateurs": utilisateurs})


@login_required
@user_passes_test(is_admin)
def admin_create_user(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        prenom = request.POST.get("prenom")
        email = request.POST.get("email")
        telephone = request.POST.get("telephone")
        sexe = request.POST.get("sexe")
        profession = request.POST.get("profession")
        adresse = request.POST.get("adresse")
        role = request.POST.get("role")
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")

        # Validation basique des mots de passe
        if role in ["PARENT", "ENSEIGNANT", "APPRENANT"]:
            if not password or not password_confirm:
                messages.error(request, "Veuillez renseigner le mot de passe et sa confirmation.")
                return redirect("admin_gestion_utilisateurs")
            if password != password_confirm:
                messages.error(request, "Les mots de passe ne correspondent pas.")
                return redirect("admin_gestion_utilisateurs")

        try:
            # CORRECTION: Créer d'abord l'utilisateur de base
            user = Utilisateur.objects.create_user(
                username=email,
                nom=nom,
                prenom=prenom,
                email=email,
                telephone=telephone,
                sexe=sexe,
                role=Utilisateur.ROLE_PARENT,  # Utiliser la constante
                adresse=adresse,
            )
            user.set_password(password)
            user.save()

            # Puis créer le parent avec les champs spécifiques
            Parent.objects.create(
                utilisateur_ptr=user,
                profession=profession,
            )
            
            messages.success(request, f"Parent {user.nom} {user.prenom} créé avec succès.")
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la création du parent: {str(e)}")
    
    return redirect("admin_gestion_utilisateurs")



@login_required
@user_passes_test(is_admin)
def admin_toggle_user(request, pk):
    utilisateur = get_object_or_404(Utilisateur, pk=pk)
    utilisateur.etat_du_compte = "INACTIF" if utilisateur.etat_du_compte == "ACTIF" else "ACTIF"
    utilisateur.save()
    return redirect("admin_gestion_utilisateurs")



@login_required
@user_passes_test(is_admin)
def admin_reset_password(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)
    u.set_password("EduTrack123")  # mot de passe temporaire
    u.save()
    messages.success(request, f"Mot de passe réinitialisé pour {u.nom} {u.prenom}.")
    return redirect("admin_gestion_utilisateurs")


# ---------------- RAPPORTS ----------------

@login_required
@user_passes_test(is_admin)
def admin_rapports_statistiques(request):
    assiduite_data = {"labels": ["6eA", "5eB", "4eC"], "values": [92, 88, 75]}
    performance_data = {"labels": ["Trim 1", "Trim 2", "Trim 3"], "values": [12.5, 13.2, 14.0]}

    context = {
        "assiduite_data_json": json.dumps(assiduite_data),
        "performance_data_json": json.dumps(performance_data),
    }
    return render(request, "rapports_statistiques.html", context)


@login_required
@user_passes_test(is_admin)
def admin_create_enseignant(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        prenom = request.POST.get("prenom")
        email = request.POST.get("email")
        telephone = request.POST.get("telephone")
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")
        sexe = request.POST.get("sexe")
        specialite = request.POST.get("specialite")

        # Validation des mots de passe
        if not password or not password_confirm:
            messages.error(request, "Veuillez renseigner le mot de passe et sa confirmation.")
            return redirect("admin_gestion_utilisateurs")
        if password != password_confirm:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return redirect("admin_gestion_utilisateurs")

        # CORRECTION: Créer d'abord l'utilisateur de base, puis l'enseignant
        try:
            # Créer l'utilisateur de base
            user = Utilisateur.objects.create_user(
                username=email,
                email=email,
                password=password,
                nom=nom,
                prenom=prenom,
                telephone=telephone,
                sexe=sexe,
                
                role=Utilisateur.ROLE_ENSEIGNANT,
                etat_du_compte=Utilisateur.ETAT_ACTIF,
            )
            
            # Créer l'enseignant avec les champs spécifiques
            enseignant = Enseignant.objects.create(
                utilisateur_ptr=user,
                specialite=specialite,
                # grade=request.POST.get("grade", ""),  # Si vous avez ce champ
            )
            
            #masque le mot de passe
            user.set_password(password)
            
            enseignant.save()
            user.save()

            messages.success(request, f"Enseignant {nom} {prenom} ajouté avec succès.")
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la création de l'enseignant: {str(e)}")
        
        return redirect("admin_gestion_utilisateurs")

    return redirect("admin_gestion_utilisateurs")


# ================== CREER APPRENANT ==================
@login_required
@user_passes_test(is_admin)
def admin_create_apprenant(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        prenom = request.POST.get("prenom")
        email = request.POST.get("email")
        telephone = request.POST.get("telephone")
        password = request.POST.get("password")
        sexe = request.POST.get("sexe")
        matricule = request.POST.get("matricule")
        date_naissance = request.POST.get("date_naissance")
        classe_id = request.POST.get("classe_id")
        parent_id = request.POST.get("parent_id")

        try:
            # Créer l'utilisateur de base
            user = Utilisateur.objects.create_user(
                username=email,
                email=email,
                password=password,
                nom=nom,
                prenom=prenom,
                telephone=telephone,
                sexe=sexe,
                role=Utilisateur.ROLE_APPRENANT  # Correction: utiliser la constante
            )

            # Récupérer les objets liés
            classe = get_object_or_404(Classe, pk=classe_id) if classe_id else None
            parent = Parent.objects.filter(pk=parent_id).first() if parent_id else None

            # Créer l'apprenant
            Apprenant.objects.create(
                utilisateur_ptr=user,
                matricule=matricule,
                date_naissance=date_naissance,
                classe=classe,
                parent=parent
            )

            messages.success(request, f"Apprenant {nom} {prenom} ajouté avec succès.")
            
        except Exception as e:
            messages.error(request, f"Erreur lors de la création de l'apprenant: {str(e)}")
        
        return redirect("admin_gestion_utilisateurs")

    classes = Classe.objects.all()
    parents = Parent.objects.all()
    return render(request, "gestion_utilisateurs.html", {"classes": classes, "parents": parents})




# ---------------- UTILISATEURS ----------------

@login_required
@user_passes_test(is_admin)
def admin_gestion_utilisateurs(request):
    enseignants = Utilisateur.objects.filter(role="ENSEIGNANT")
    apprenants = Utilisateur.objects.filter(role="APPRENANT")
    parents = Utilisateur.objects.filter(role="PARENT")
    classes = Classe.objects.all()
    return render(request, "gestion_utilisateurs.html", {
        "enseignants": enseignants,
        "apprenants": apprenants,
        "parents": parents,
        "classes": classes,
    })




@login_required
@user_passes_test(is_admin)
def admin_edit_user(request, pk):
    user = get_object_or_404(Utilisateur, pk=pk)
    if request.method == "POST":
        user.nom = request.POST.get("nom", user.nom)
        user.prenom = request.POST.get("prenom", user.prenom)
        user.email = request.POST.get("email", user.email)
        user.telephone = request.POST.get("telephone", user.telephone)
        user.save()
        messages.success(request, f"Utilisateur {user.nom} {user.prenom} modifié.")
        return redirect("admin_gestion_utilisateurs")
    return render(request, "edit_user.html", {"user": user})


@login_required
@user_passes_test(is_admin)
def admin_delete_user(request, pk):
    utilisateur = get_object_or_404(Utilisateur, pk=pk)
    utilisateur.delete()
    messages.success(request, "Utilisateur supprimé avec succès.")
    return redirect("admin_gestion_utilisateurs")




@login_required
@user_passes_test(is_admin)
def admin_assign_parent(request, pk):
    """Affecter un parent à un apprenant"""
    # CORRECTION: pk correspond à l'ID de l'utilisateur, pas directement à l'apprenant
    try:
        apprenant = Apprenant.objects.get(pk=pk)
    except Apprenant.DoesNotExist:
        messages.error(request, "Apprenant introuvable.")
        return redirect("admin_gestion_utilisateurs")
    
    if request.method == "POST":
        parent_id = request.POST.get("parent_id")
        if parent_id:
            try:
                parent = Parent.objects.get(pk=parent_id)
                # Vérifier si l'apprenant n'a pas déjà ce parent
                if apprenant.idparent == parent:
                    messages.info(request, f"{apprenant.nom} {apprenant.prenom} est déjà affecté à ce parent.")
                else:
                    ancien_parent = apprenant.idparent
                    apprenant.idparent = parent
                    apprenant.save()
                    
                    # Message informatif
                    if ancien_parent:
                        messages.success(request, 
                            f"{apprenant.nom} {apprenant.prenom} transféré de {ancien_parent.nom} {ancien_parent.prenom} "
                            f"vers {parent.nom} {parent.prenom}")
                    else:
                        messages.success(request, 
                            f"{apprenant.nom} {apprenant.prenom} affecté au parent {parent.nom} {parent.prenom}")
                    
            except Parent.DoesNotExist:
                messages.error(request, "Parent introuvable")
        else:
            messages.error(request, "Veuillez sélectionner un parent")
    
    return redirect("admin_gestion_utilisateurs")




from django.http import JsonResponse


@login_required
@user_passes_test(is_admin)
def admin_assign_classe_apprenant(request, pk):
    # CORRECTION: Chercher l'apprenant par l'ID de l'utilisateur
    apprenant = get_object_or_404(Apprenant, utilisateur__pk=pk)
    
    if request.method == "POST":
        classe_id = request.POST.get("classe_id")
        if classe_id:
            classe = get_object_or_404(Classe, pk=classe_id)
            apprenant.classe = classe
            apprenant.save()
            messages.success(request, f"{apprenant.utilisateur.nom} affecté à la classe {classe.code}")
        else:
            messages.error(request, "Veuillez sélectionner une classe")
    
    return redirect("admin_gestion_utilisateurs")




@login_required
@user_passes_test(is_admin)
def admin_assign_classe(request, pk):
    enseignant = get_object_or_404(Utilisateur, pk=pk, role="ENSEIGNANT")
    if request.method == "POST":
        classes_ids = request.POST.getlist("classes")
        enseignant.classes.set(classes_ids)
        messages.success(request, f"Enseignant {enseignant.nom} affecté à ses classes.")
        return redirect("admin_gestion_utilisateurs")
    classes = Classe.objects.all()
    return render(request, "gestion_classe.html", {"enseignant": enseignant, "classes": classes})


@login_required
@user_passes_test(is_admin)
def admin_assign_classe_ajax(request, pk):
    """Version AJAX améliorée pour l'assignation de classe"""
    if request.method == "POST":
        try:
            apprenant = get_object_or_404(Apprenant, pk=pk)
            classe_id = request.POST.get("classe_id")
            
            if classe_id:
                classe = get_object_or_404(Classe, pk=classe_id)
                
                # Vérifier si l'apprenant n'est pas déjà dans cette classe
                if apprenant.classe == classe:
                    return JsonResponse({
                        'status': 'info',
                        'classe': classe.code,
                        'message': f'{apprenant.nom} {apprenant.prenom} est déjà dans la classe {classe.code}'
                    })
                
                ancienne_classe = apprenant.classe
                apprenant.classe = classe
                apprenant.save()
                
                # Message informatif selon le contexte
                if ancienne_classe:
                    message = f'{apprenant.nom} {apprenant.prenom} transféré de {ancienne_classe.code} vers {classe.code}'
                else:
                    message = f'{apprenant.nom} {apprenant.prenom} affecté à la classe {classe.code}'
                
                return JsonResponse({
                    'status': 'success',
                    'classe': classe.code,
                    'message': message,
                    'classe_info': f'{classe.code} - {classe.nom} ({classe.niveau.libelle})'
                })
            else:
                return JsonResponse({
                    'status': 'error',
                    'message': 'Veuillez sélectionner une classe'
                })
                
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Erreur: {str(e)}'
            })
    
    return JsonResponse({'status': 'error', 'message': 'Méthode non autorisée'})



def admin_assign_parent(request, pk):
    print(f"Recherche apprenant avec ID: {pk}")
    print(f"Apprenants existants: {list(Apprenant.objects.values_list('id', flat=True))}")
    # ... reste du code
#ajoute le message de succès dans le fichier gestion_utilisateur.html 
# et gestion_classse.html juste le bout de code et le css 
# et javascript NB:le message disparaît à 3s