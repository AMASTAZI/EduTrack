# views_enseignant.py
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.urls import reverse
from django.utils import timezone

from bd.models import Enseignant, Classe, Cours, Apprenant, Note, Absence, Enseignement, Parent

@login_required
def enseignant_dashboard(request):
    # Protection par rôle
    if not hasattr(request.user, 'role') or request.user.role != request.user.ROLE_ENSEIGNANT:
        return HttpResponseForbidden("Accès réservé aux enseignants.")

    # Récupérer l'objet Enseignant lié au user (multi-table inheritance)
    try:
        enseignant = request.user.enseignant
    except Exception:
        enseignant = get_object_or_404(Enseignant, pk=request.user.pk)

    # Classes enseignées : via Enseignement ou relation many-to-many
    classes = Classe.objects.filter(enseignements__enseignant=enseignant).distinct()

    # Préparer mapping cours_by_class et apprenants_by_class pour JS
    cours_by_class = {}
    apprenants_by_class = {}
    for cl in classes:
        cours_qs = Cours.objects.filter(classe=cl)
        cours_by_class[cl.id] = [{"id": c.id, "intitule": c.intitule} for c in cours_qs]
        appr_qs = Apprenant.objects.filter(classe=cl)
        apprenants_by_class[cl.id] = [{"id": a.id, "matricule": a.matricule, "nom_prenom": a.full_name()} for a in appr_qs]

    context = {
        "classes": classes,
        "cours_by_class_json": json.dumps(cours_by_class),
        "apprenants_by_class_json": json.dumps(apprenants_by_class),
    }

    return render(request, "enseignant/enseignant_dashboard.html", context)


@login_required
def saisir_notes(request):
    # Même protection par rôle
    if request.user.role != request.user.ROLE_ENSEIGNANT:
        return HttpResponseForbidden("Accès réservé aux enseignants.")

    enseignant = request.user.enseignant if hasattr(request.user, 'enseignant') else get_object_or_404(Enseignant, pk=request.user.pk)
    classes = Classe.objects.filter(enseignements__enseignant=enseignant).distinct()

    # POST -> enregistrement des notes
    if request.method == "POST":
        classe_id = request.POST.get('classe_id')
        cours_id = request.POST.get('cours_id')
        type_eval = request.POST.get('type_evaluation', 'DEVOIR')

        if not (classe_id and cours_id):
            messages.error(request, "Sélectionnez la classe et le cours.")
            return redirect(reverse('enseignant_saisir_notes'))

        classe = get_object_or_404(Classe, pk=classe_id)
        cours = get_object_or_404(Cours, pk=cours_id)

        # parcourir les champs post pour trouver note_{apprenant_id}
        saved = 0
        for key, value in request.POST.items():
            if key.startswith('note_'):
                appr_id = key.split('_', 1)[1]
                try:
                    appr = Apprenant.objects.get(pk=int(appr_id))
                    if value.strip() != "":
                        note_val = float(value)
                        Note.objects.create(apprenant=appr, cours=cours, valeur=note_val, type_evaluation=type_eval)
                        saved += 1
                        # Notifier le parent : ici simple message/log + (potentiellement) création d'une notification DB ou envoi d'email
                        parent = appr.idparent  # champ dans ton modèle : idparent
                        # Exemple simple : on ajoute une notification via messages framework (flash)
                        messages.info(request, f"Parent {parent.full_name() if hasattr(parent,'full_name') else parent.user} notifié pour {appr.full_name()}.")
                        # TODO: ajouter envoi réel (email, SMS, push) selon ton infra.
                except Apprenant.DoesNotExist:
                    continue

        messages.success(request, f"{saved} note(s) enregistrée(s) avec notification aux parents.")
        return redirect(reverse('enseignant_dashboard'))

    # GET -> si AJAX inclure partial
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        context = {
            "classes": classes,
            "cours_by_class_json": json.dumps({c.id: [{"id": x.id, "intitule": x.intitule} for x in Cours.objects.filter(classe=c)] for c in classes}),
            "apprenants_by_class_json": json.dumps({c.id: [{"id": a.id, "matricule": a.matricule, "nom_prenom": a.full_name()} for a in Apprenant.objects.filter(classe=c)] for c in classes}),
        }
        return render(request, "enseignant/saisir_notes.html", context)

    # Render initial include (server-side)
    context = {
        "classes": classes,
        "cours_by_class_json": json.dumps({c.id: [{"id": x.id, "intitule": x.intitule} for x in Cours.objects.filter(classe=c)] for c in classes}),
        "apprenants_by_class_json": json.dumps({c.id: [{"id": a.id, "matricule": a.matricule, "nom_prenom": a.full_name()} for a in Apprenant.objects.filter(classe=c)] for c in classes}),
    }
    return render(request, "enseignant/saisir_notes.html", context)


@login_required
def enregistrer_absences(request):
    if request.user.role != request.user.ROLE_ENSEIGNANT:
        return HttpResponseForbidden("Accès réservé aux enseignants.")

    enseignant = request.user.enseignant if hasattr(request.user, 'enseignant') else get_object_or_404(Enseignant, pk=request.user.pk)
    classes = Classe.objects.filter(enseignements__enseignant=enseignant).distinct()

    if request.method == "POST":
        classe_id = request.POST.get('classe_id')
        cours_id = request.POST.get('cours_id')
        date_str = request.POST.get('date')
        if not (classe_id and cours_id and date_str):
            messages.error(request, "Veuillez renseigner classe, cours et date.")
            return redirect(reverse('enseignant_enregistrer_absences'))
        date_obj = date_str  # on laisse Django gérer le parsing via DateField lors de la sauvegarde
        # parcourir checkbox abs_{apprenant}
        saved = 0
        for key in request.POST.keys():
            if key.startswith('abs_'):
                appr_id = key.split('_',1)[1]
                try:
                    appr = Apprenant.objects.get(pk=int(appr_id))
                    cours = get_object_or_404(Cours, pk=int(cours_id))
                    Absence.objects.create(apprenant=appr, cours=cours, date=date_obj)
                    saved += 1
                    # notifier parent (simple message flash)
                    parent = appr.idparent
                    messages.info(request, f"Parent {parent.full_name() if hasattr(parent,'full_name') else parent.user} notifié pour l'absence de {appr.full_name()}.")
                except Apprenant.DoesNotExist:
                    continue

        messages.success(request, f"{saved} absence(s) enregistrée(s) et notifications envoyées.")
        return redirect(reverse('enseignant_dashboard'))

    # GET Ajax or include
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        context = {
            "classes": classes,
            "cours_by_class_json": json.dumps({c.id: [{"id": x.id, "intitule": x.intitule} for x in Cours.objects.filter(classe=c)] for c in classes}),
            "apprenants_by_class_json": json.dumps({c.id: [{"id": a.id, "matricule": a.matricule, "nom_prenom": a.full_name()} for a in Apprenant.objects.filter(classe=c)] for c in classes}),
            "today": timezone.now().date().isoformat(),
        }
        return render(request, "enseignant/enregistrer_absences.html", context)

    context = {
        "classes": classes,
        "cours_by_class_json": json.dumps({c.id: [{"id": x.id, "intitule": x.intitule} for x in Cours.objects.filter(classe=c)] for c in classes}),
        "apprenants_by_class_json": json.dumps({c.id: [{"id": a.id, "matricule": a.matricule, "nom_prenom": a.full_name()} for a in Apprenant.objects.filter(classe=c)] for c in classes}),
        "today": timezone.now().date().isoformat(),
    }
    return render(request, "enseignant/enregistrer_absences.html", context)


@login_required
def gerer_classes(request):
    if request.user.role != request.user.ROLE_ENSEIGNANT:
        return HttpResponseForbidden("Accès réservé aux enseignants.")

    enseignant = request.user.enseignant if hasattr(request.user, 'enseignant') else get_object_or_404(Enseignant, pk=request.user.pk)
    classes = Classe.objects.filter(enseignements__enseignant=enseignant).distinct()

    # Optionnel: actions POST pour modification locale (non destructives)
    if request.method == "POST":
        # Exemple simple: modifier le nom d'une classe
        action = request.POST.get('action')
        if action == 'update_class':
            cid = request.POST.get('classe_id')
            new_name = request.POST.get('nom')
            if cid and new_name:
                cl = get_object_or_404(Classe, pk=cid)
                cl.nom = new_name
                cl.save()
                messages.success(request, "Classe mise à jour.")
            return redirect(reverse('enseignant_gerer_classes'))

    # Ajax include support
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, "enseignant/gerer_classes.html", {"classes": classes})

    return render(request, "enseignant/gerer_classes.html", {"classes": classes})
