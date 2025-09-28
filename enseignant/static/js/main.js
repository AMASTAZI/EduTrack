function confirmAction(message) {
    return confirm(message);
}

// Gestion du menu hamburger pour mobile
document.addEventListener('DOMContentLoaded', () => {
    const menuToggle = document.querySelector('.menu-toggle');
    const aside = document.querySelector('aside');
    if (menuToggle && aside) {
        menuToggle.addEventListener('click', () => {
            aside.classList.toggle('active');
        });
    }
});

// Fonction générique pour les appels AJAX
async function fetchData(url, errorElementId) {
    const errorElement = document.getElementById(errorElementId);
    const loadingElement = document.getElementById('loading-' + errorElementId);
    try {
        if (loadingElement) loadingElement.style.display = 'block';
        if (errorElement) errorElement.textContent = '';
        const response = await fetch(url, {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        });
        if (!response.ok) throw new Error('Erreur réseau: ' + response.status);
        return await response.json();
    } catch (error) {
        console.error('Erreur:', error);
        if (errorElement) errorElement.textContent = 'Erreur lors du chargement des données.';
        return null;
    } finally {
        if (loadingElement) loadingElement.style.display = 'none';
    }
}

// Fonction générique pour soumettre un formulaire en AJAX
async function submitForm(formId, url, successCallback, errorElementId) {
    const form = document.getElementById(formId);
    const errorElement = document.getElementById(errorElementId);
    const loadingElement = document.getElementById('loading-' + errorElementId);
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(form);
        try {
            if (loadingElement) loadingElement.style.display = 'block';
            if (errorElement) errorElement.textContent = '';
            const response = await fetch(url, {
                method: 'POST',
                body: formData,
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            const data = await response.json();
            if (data.success) {
                successCallback(data);
                form.reset();
            } else {
                if (errorElement) errorElement.textContent = data.error || 'Erreur lors de la soumission.';
            }
        } catch (error) {
            console.error('Erreur:', error);
            if (errorElement) errorElement.textContent = 'Erreur lors de la soumission.';
        } finally {
            if (loadingElement) loadingElement.style.display = 'none';
        }
    });
}