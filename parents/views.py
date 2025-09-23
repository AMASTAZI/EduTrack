from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from bd.models import Parent, Apprenant, Paiement, Note, Absence, Enseignant

@login_required
def parent_dashboard(request):
    if request.user.role != 'PARENT':
        return redirect('home')
    return render(request, 'parent_dashboard.html', {'user': request.user})

@login_required
def profil_parent(request):
    if request.method == 'POST':
        parent = request.user
        parent.nom = request.POST.get('nom')
        parent.prenom = request.POST.get('prenom')
        parent.telephone = request.POST.get('telephone')
        parent.adresse = request.POST.get('adresse')
        parent.profession = request.POST.get('profession')
        parent.save()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return render(request, 'profil_parent.html', {'user': parent})
        return redirect('parent_dashboard')
    return render(request, 'profil_parent.html', {'user': request.user})

@login_required
def liste_enfants(request):
    enfants = Apprenant.objects.filter(idparent=request.user)
    return render(request, 'liste_enfants.html', {'enfants': enfants})

@login_required
def suivi_notes_absences(request):
    enfants = Apprenant.objects.filter(idparent=request.user)
    return render(request, 'suivi_notes_absences.html', {'enfants': enfants})

@login_required
def notes_enfant(request, enfant_id):
    enfant = Apprenant.objects.get(id=enfant_id, idparent=request.user)
    notes = Note.objects.filter(apprenant=enfant)
    return render(request, 'notes_partial.html', {'notes': notes, 'enfant': enfant})

@login_required
def absences_enfant(request, enfant_id):
    enfant = Apprenant.objects.get(id=enfant_id, idparent=request.user)
    absences = Absence.objects.filter(apprenant=enfant)
    return render(request, 'absences_partial.html', {'absences': absences, 'enfant': enfant})

@login_required
def paiements(request):
    paiements = Paiement.objects.filter(parent=request.user)
    return render(request, 'paiements.html', {'paiements': paiements})

@login_required
def messagerie(request):
    enseignants = Enseignant.objects.all()
    return render(request, 'messagerie.html', {'enseignants': enseignants})

@login_required
def notifications(request):
    # Assumer un modèle Notification (à créer si besoin)
    notifications = []  # Remplacer par requête réelle
    return render(request, 'notifications.html', {'notifications': notifications})

