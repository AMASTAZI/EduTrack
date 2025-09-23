import json
from django.contrib.auth.views import PasswordResetCompleteView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse

from bd.models import Parent, Utilisateur, Classe, Niveau, Paiement, Bulletin, Apprenant, Enseignant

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
    classes = Classe.objects.all()
    niveaux = Niveau.objects.all()
    return render(request, "gestion_classes.html", {"classes": classes, "niveaux": niveaux})


@login_required

@user_passes_test(is_admin)
def admin_create_classe(request):
    if request.method == "POST":
        code = request.POST.get("code")
        nom = request.POST.get("nom")
        niveau_id = request.POST.get("niveau_id")
        autre_niveau = request.POST.get("autre_niveau")

        # Cas : "Autre"
        if niveau_id == "autre" and autre_niveau:
            niveau = Niveau.objects.create(libelle=autre_niveau)
        else:
            niveau = get_object_or_404(Niveau, pk=niveau_id)

        Classe.objects.create(code=code, nom=nom, niveau=niveau, effectif=0)
        messages.success(request, "Classe créée avec succès.")

    return redirect("admin_gestion_classes")

@login_required
@user_passes_test(is_admin)
def admin_edit_user(request, pk):
    user = get_object_or_404(Utilisateur, pk=pk)
    if request.method == "POST":
        user.nom = request.POST.get("nom", user.nom)
        user.prenom = request.POST.get("prenom", user.prenom)
        user.email = request.POST.get("email", user.email)
        user.role = request.POST.get("role", user.role)
        user.save()
        messages.success(request, f"Utilisateur {user.full_name} modifié avec succès.")
        return redirect("admin_gestion_utilisateurs")
    return render(request, "edit_user.html", {"user": user})


@login_required
@user_passes_test(is_admin)
def admin_delete_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    classe.delete()
    messages.success(request, "Classe supprimée.")
    return redirect("admin_gestion_classes")


@login_required
@user_passes_test(is_admin)
def admin_edit_classe(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    if request.method == "POST":
        classe.nom = request.POST.get("nom", classe.nom)
        classe.code = request.POST.get("code", classe.code)
        classe.save()
        messages.success(request, "Classe mise à jour.")
        return redirect("admin_gestion_classes")
    return render(request, "edit_classe.html", {"classe": classe})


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


@login_required
@user_passes_test(is_admin)
def admin_affecter_enseignants(request, pk):
    classe = get_object_or_404(Classe, pk=pk)
    enseignants = Enseignant.objects.all()

    if request.method == "POST":
        enseignants_ids = request.POST.getlist("enseignants")
        classe.enseignants.set(enseignants_ids)  # ManyToManyField sur Classe
        classe.save()
        messages.success(request, f"Enseignants affectés à {classe.nom}.")
        return redirect("admin_gestion_classes")

    return render(request, "affecter_enseignants.html", {"classe": classe, "enseignants": enseignants})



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
        telephone=request.POST.get("telephone")
        sexe=request.POST.get("sexe")
        profession=request.POST.get("profession")
        adresse=request.POST.get("adresse")
        Password=request.POST.get("password")
        role = request.POST.get("role")
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")

        # Validation basique des mots de passe pour les rôles nécessitant une connexion directe (ex: PARENT)
        if role in ["PARENT", "ENSEIGNANT", "APPRENANT"]:
            if not password or not password_confirm:
                messages.error(request, "Veuillez renseigner le mot de passe et sa confirmation.")
                return redirect("admin_gestion_utilisateurs")
            if password != password_confirm:
                messages.error(request, "Les mots de passe ne correspondent pas.")
                return redirect("admin_gestion_utilisateurs")

        user = Parent.objects.create_user(
            username=email,
            nom=nom,
            prenom=prenom,
            email=email,
            telephone=telephone,
            sexe=sexe,
            profession=profession,
            adresse=adresse,
            role="PARENT",

        )
        user.set_password(password)
        user.save()
        messages.success(request, f"Utilisateur {user.nom} {user.prenom} créé.")
    return redirect("admin_gestion_utilisateurs")


@login_required
@user_passes_test(is_admin)
def admin_toggle_user(request, pk):
    u = get_object_or_404(Utilisateur, pk=pk)
    u.etat_du_compte = Utilisateur.ETAT_INACTIF if u.etat_du_compte == Utilisateur.ETAT_ACTIF else Utilisateur.ETAT_ACTIF
    u.save()
    messages.success(request, f"Compte de {u.nom} basculé en {u.get_etat_du_compte_display()}.")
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
        password = request.POST.get("password")  # mot de passe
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

        # Création de l'utilisateur
        user = Utilisateur(
            username=email,
            email=email,
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            sexe=sexe,
            specialite=specialite,
            role="ENSEIGNANT",
            etat_du_compte="ACTIF",
        )
        user.set_password(password)  # hash sécurisé du mot de passe
        user.save()

        # Optionnel: enregistrer des méta-informations spécifiques enseignant si votre modèle le permet
        # (la base actuelle gère les rôles via Utilisateur)

        messages.success(request, f"Enseignant {nom} {prenom} ajouté avec succès.")
        return redirect("admin_gestion_utilisateurs")

    return render(request, "admin/add_enseignant.html")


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

        user = Utilisateur.objects.create_user(
            username=email,
            email=email,
            password=password,
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            sexe=sexe,
            role="APPRENANT"
        )

        classe = get_object_or_404(Classe, pk=classe_id)
        parent = Parent.objects.filter(pk=parent_id).first() if parent_id else None

        Apprenant.objects.create(
            utilisateur=user,
            matricule=matricule,
            date_naissance=date_naissance,
            classe=classe,
            parent=parent
        )

        messages.success(request, f"Apprenant {nom} {prenom} ajouté avec succès.")
        return redirect("admin_gestion_utilisateurs")

    classes = Classe.objects.all()
    parents = Parent.objects.all()
    return render(request, "admin/add_apprenant.html", {"classes": classes, "parents": parents})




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
    user = get_object_or_404(Utilisateur, pk=pk)
    user.delete()
    messages.success(request, "Utilisateur supprimé.")
    return redirect("admin_gestion_utilisateurs")


@login_required
@login_required
@user_passes_test(is_admin)
def admin_assign_parent(request, pk):
    # On travaille bien sur le modèle Apprenant (hérite de Utilisateur)
    apprenant = get_object_or_404(Apprenant, pk=pk)

    if request.method == "POST":
        parent_id = request.POST.get("parent_id")
        parent = get_object_or_404(Parent, pk=parent_id)

        apprenant.parent = parent
        apprenant.save()

        messages.success(
            request,
            f"Apprenant {apprenant.utilisateur.nom} {apprenant.utilisateur.prenom} "
            f"affecté à {parent.utilisateur.nom} {parent.utilisateur.prenom}."
        )
        return redirect("admin_gestion_utilisateurs")

    # On envoie tous les parents existants au template
    parents = Parent.objects.all()
    return render(
        request,
        ".html",
        {"apprenant": apprenant, "parents": parents}
    )



from django.http import JsonResponse

@login_required
@user_passes_test(is_admin)
def admin_assign_classe_apprenant(request, pk):
    if request.method == "POST":
        apprenant = get_object_or_404(Apprenant, pk=pk)
        classe_id = request.POST.get("classe_id")
        if classe_id:
            classe = get_object_or_404(Classe, pk=classe_id)
            apprenant.classe = classe
            apprenant.save()
            return JsonResponse({"status": "success", "classe": classe.code})
        return JsonResponse({"status": "error", "message": "Classe invalide"})
    return JsonResponse({"status": "error", "message": "Méthode non autorisée"})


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
    return render(request, "admin/assign_classe.html", {"enseignant": enseignant, "classes": classes})
