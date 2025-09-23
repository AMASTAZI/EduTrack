document.addEventListener('DOMContentLoaded', function() {
    // Navigation entre les sections
    const navItems = document.querySelectorAll('.nav-item');
    const contentSections = document.querySelectorAll('.content-section');
    
    navItems.forEach(item => {
        item.addEventListener('click', function() {
            const targetPage = this.getAttribute('data-page');
            
            // Mettre à jour la navigation
            navItems.forEach(navItem => navItem.classList.remove('active'));
            this.classList.add('active');
            
            // Afficher la section correspondante
            contentSections.forEach(section => section.classList.remove('active'));
            document.getElementById(`${targetPage}-section`).classList.add('active');
        });
    });
    
    // Gestion des formulaires
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Simulation de sauvegarde
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Traitement...';
            submitBtn.disabled = true;
            
            // Simuler une requête AJAX
            setTimeout(() => {
                alert('Données sauvegardées avec succès!');
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            }, 1500);
        });
    });
    
    // Fonction pour charger dynamiquement le contenu
    function loadContent(section, url) {
        const contentSection = document.getElementById(`${section}-section`);
        contentSection.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Chargement...</div>';
        
        // Simulation de chargement asynchrone
        setTimeout(() => {
            // En situation réelle, on ferait une requête AJAX ici
            contentSection.innerHTML = `<h2>Contenu de ${section} chargé</h2>`;
        }, 800);
    }
    
    // Initialisation des tooltips
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(tooltip => {
        tooltip.addEventListener('mouseenter', function() {
            const tooltipText = this.getAttribute('data-tooltip');
            const tooltipEl = document.createElement('div');
            tooltipEl.className = 'tooltip';
            tooltipEl.textContent = tooltipText;
            document.body.appendChild(tooltipEl);
            
            const rect = this.getBoundingClientRect();
            tooltipEl.style.top = `${rect.top - tooltipEl.offsetHeight - 10}px`;
            tooltipEl.style.left = `${rect.left + rect.width / 2 - tooltipEl.offsetWidth / 2}px`;
            
            this.addEventListener('mouseleave', function() {
                document.body.removeChild(tooltipEl);
            });
        });
    });
    
    // Gestion des onglets internes
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            const targetTab = this.getAttribute('data-tab');
            
            // Mettre à jour les boutons d'onglets
            tabButtons.forEach(btn => btn.classList.remove('active'));
            this.classList.add('active');
            
            // Afficher le contenu d'onglet correspondant
            tabPanes.forEach(pane => pane.classList.remove('active'));
            document.getElementById(`${targetTab}-tab`).classList.add('active');
        });
    });
});