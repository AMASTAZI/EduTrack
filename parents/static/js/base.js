// parent_dashboard.js
document.addEventListener('DOMContentLoaded', function() {
    
    // ===== NAVIGATION ENTRE LES SECTIONS =====
    initSectionNavigation();
    
    // ===== GESTION DU PROFIL =====
    initProfilManagement();
    
    // ===== ANIMATIONS D'ENTRÉE =====
    initAnimations();
    
    // ===== NOTIFICATIONS =====
    initNotifications();
    
    // ===== RECHERCHE ET FILTRES =====
    initSearchAndFilters();
    
    // ===== TOOLTIPS ET INTERACTIONS =====
    initTooltips();
    
    // ===== GESTION DES FORMULAIRES =====
    initFormHandlers();
});

// ===== NAVIGATION ENTRE SECTIONS =====
function initSectionNavigation() {
    const navItems = document.querySelectorAll('.nav-item[data-page]');
    const sections = document.querySelectorAll('.content-section');
    
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            
            const pageType = this.getAttribute('data-page');
            const targetHref = this.querySelector('a').getAttribute('href');
            
            // Si c'est un lien externe, navigue normalement
            if (targetHref && !targetHref.startsWith('#')) {
                window.location.href = targetHref;
                return;
            }
            
            // Sinon, navigation interne
            switchToSection(pageType, this);
        });
    });
}

function switchToSection(sectionName, activeNavItem) {
    // Retirer la classe active de tous les éléments
    document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
        section.style.display = 'none';
    });
    
    // Activer l'élément de navigation
    activeNavItem.classList.add('active');
    
    // Afficher la section correspondante
    const targetSection = document.getElementById(sectionName + '-section');
    if (targetSection) {
        targetSection.classList.add('active');
        targetSection.style.display = 'block';
        
        // Animation d'entrée
        targetSection.style.opacity = '0';
        targetSection.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            targetSection.style.transition = 'all 0.3s ease';
            targetSection.style.opacity = '1';
            targetSection.style.transform = 'translateY(0)';
        }, 50);
        
        // Mettre à jour l'URL si nécessaire
        updateURL(sectionName);
        
        // Charger les données spécifiques à la section
        loadSectionData(sectionName);
    }
}

function updateURL(sectionName) {
    const newURL = window.location.pathname + '#' + sectionName;
    window.history.pushState({section: sectionName}, '', newURL);
}

// ===== GESTION DU PROFIL =====
function initProfilManagement() {
    // Gérer les boutons de modification du profil
    window.toggleEditMode = function() {
        const form = document.getElementById('profil-form');
        const inputs = form.querySelectorAll('input[readonly]');
        const actions = form.querySelector('.form-actions');
        const editBtn = form.parentElement.querySelector('.btn-primary');
        
        inputs.forEach(input => {
            input.removeAttribute('readonly');
            input.classList.add('editable');
        });
        
        if (actions) {
            actions.style.display = 'flex';
        }
        
        if (editBtn) {
            editBtn.style.display = 'none';
        }
        
        // Focus sur le premier champ
        if (inputs.length > 0) {
            inputs[0].focus();
        }
    };
    
    window.cancelEditMode = function() {
        const form = document.getElementById('profil-form');
        const inputs = form.querySelectorAll('input.editable');
        const actions = form.querySelector('.form-actions');
        const editBtn = form.parentElement.querySelector('.btn-primary');
        
        inputs.forEach(input => {
            input.setAttribute('readonly', true);
            input.classList.remove('editable');
        });
        
        if (actions) {
            actions.style.display = 'none';
        }
        
        if (editBtn) {
            editBtn.style.display = 'inline-flex';
        }
        
        form.reset();
    };
}

// ===== ANIMATIONS D'ENTRÉE =====
function initAnimations() {
    // Animation des cartes au chargement
    animateCards();
    
    // Animation des stats
    animateStats();
    
    // Observer pour les animations au scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('slide-in-up');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observer les cartes qui ne sont pas encore visibles
    document.querySelectorAll('.card:not(.animated)').forEach(card => {
        observer.observe(card);
    });
}

function animateCards() {
    const cards = document.querySelectorAll('.card, .child-card, .stat-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
            card.classList.add('animated');
        }, index * 100);
    });
}

function animateStats() {
    const statNumbers = document.querySelectorAll('.stat-info h3');
    
    statNumbers.forEach(stat => {
        const finalNumber = parseInt(stat.textContent) || 0;
        let currentNumber = 0;
        const increment = Math.ceil(finalNumber / 30);
        
        const counter = setInterval(() => {
            currentNumber += increment;
            if (currentNumber >= finalNumber) {
                stat.textContent = finalNumber;
                clearInterval(counter);
            } else {
                stat.textContent = currentNumber;
            }
        }, 50);
    });
}

// ===== GESTION DES NOTIFICATIONS =====
function initNotifications() {
    // Marquer toutes les notifications comme lues
    window.markAllAsRead = function() {
        const notifications = document.querySelectorAll('.notification-item.unread');
        notifications.forEach((notification, index) => {
            setTimeout(() => {
                notification.classList.remove('unread');
                notification.style.transition = 'all 0.3s ease';
            }, index * 100);
        });
        
        // Mettre à jour le badge
        const badge = document.querySelector('.notification-badge');
        if (badge) {
            badge.style.transition = 'all 0.3s ease';
            badge.style.transform = 'scale(0)';
            setTimeout(() => {
                badge.style.display = 'none';
            }, 300);
        }
        
        // Appel AJAX pour marquer comme lu côté serveur
        markNotificationsAsRead();
        
        showToast('Toutes les notifications ont été marquées comme lues', 'success');
    };
}

function markNotificationsAsRead() {
    fetch('/parent/api/notifications/mark-all-read/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (!data.success) {
            console.error('Erreur lors du marquage des notifications');
        }
    })
    .catch(error => {
        console.error('Erreur réseau:', error);
    });
}

// ===== RECHERCHE ET FILTRES =====
function initSearchAndFilters() {
    // Recherche dans la liste des enfants
    const searchInput = document.getElementById('search-enfants');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const childCards = document.querySelectorAll('.child-card');
            
            childCards.forEach(card => {
                const childName = card.querySelector('.child-info h3').textContent.toLowerCase();
                const childMatricule = card.querySelector('.child-info p').textContent.toLowerCase();
                
                if (childName.includes(searchTerm) || childMatricule.includes(searchTerm)) {
                    card.style.display = 'flex';
                    card.style.animation = 'fadeIn 0.3s ease';
                } else {
                    card.style.display = 'none';
                }
            });
        });
    }
    
    // Filtres pour les paiements
    const statusFilter = document.getElementById('filter-status');
    if (statusFilter) {
        statusFilter.addEventListener('change', function() {
            const selectedStatus = this.value;
            filterPayments(selectedStatus);
        });
    }
}

function filterPayments(status) {
    const rows = document.querySelectorAll('.table tbody tr');
    
    rows.forEach(row => {
        if (!status || row.dataset.status === status) {
            row.style.display = '';
            row.style.animation = 'fadeIn 0.3s ease';
        } else {
            row.style.display = 'none';
        }
    });
}

// ===== TOOLTIPS ET INTERACTIONS =====
function initTooltips() {
    // Créer des tooltips pour les éléments avec data-tooltip
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
    
    // Hover effects pour les cartes
    const hoverCards = document.querySelectorAll('.child-card, .stat-card, .message-item');
    
    hoverCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
}

function showTooltip(event) {
    const element = event.target;
    const tooltipText = element.dataset.tooltip;
    
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = tooltipText;
    tooltip.style.cssText = `
        position: absolute;
        background: #333;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-size: 0.875rem;
        z-index: 1000;
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.3s ease;
    `;
    
    document.body.appendChild(tooltip);
    
    const rect = element.getBoundingClientRect();
    tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
    tooltip.style.top = rect.top - tooltip.offsetHeight - 8 + 'px';
    
    setTimeout(() => {
        tooltip.style.opacity = '1';
    }, 50);
    
    element._tooltip = tooltip;
}

function hideTooltip(event) {
    const element = event.target;
    const tooltip = element._tooltip;
    
    if (tooltip) {
        tooltip.style.opacity = '0';
        setTimeout(() => {
            if (tooltip.parentNode) {
                tooltip.parentNode.removeChild(tooltip);
            }
        }, 300);
        delete element._tooltip;
    }
}

// ===== GESTION DES FORMULAIRES =====
function initFormHandlers() {
    // Validation des formulaires en temps réel
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');
        
        inputs.forEach(input => {
            input.addEventListener('blur', validateField);
            input.addEventListener('input', clearFieldError);
        });
        
        form.addEventListener('submit', handleFormSubmit);
    });
}

function validateField(event) {
    const field = event.target;
    const value = field.value.trim();
    const fieldName = field.name;
    
    let isValid = true;
    let errorMessage = '';
    
    // Validation selon le type de champ
    if (field.required && !value) {
        isValid = false;
        errorMessage = 'Ce champ est obligatoire';
    } else if (field.type === 'email' && value && !isValidEmail(value)) {
        isValid = false;
        errorMessage = 'Format d\'email invalide';
    } else if (field.type === 'tel' && value && !isValidPhone(value)) {
        isValid = false;
        errorMessage = 'Format de téléphone invalide';
    }
    
    if (!isValid) {
        showFieldError(field, errorMessage);
    } else {
        clearFieldError(field);
    }
    
    return isValid;
}

function showFieldError(field, message) {
    field.classList.add('error');
    
    let errorElement = field.parentNode.querySelector('.field-error');
    if (!errorElement) {
        errorElement = document.createElement('div');
        errorElement.className = 'field-error';
        errorElement.style.cssText = `
            color: #ef4444;
            font-size: 0.875rem;
            margin-top: 0.25rem;
        `;
        field.parentNode.appendChild(errorElement);
    }
    
    errorElement.textContent = message;
}

function clearFieldError(field) {
    field.classList.remove('error');
    const errorElement = field.parentNode.querySelector('.field-error');
    if (errorElement) {
        errorElement.remove();
    }
}

function handleFormSubmit(event) {
    const form = event.target;
    const inputs = form.querySelectorAll('input, select, textarea');
    let hasErrors = false;
    
    inputs.forEach(input => {
        if (!validateField({target: input})) {
            hasErrors = true;
        }
    });
    
    if (hasErrors) {
        event.preventDefault();
        showToast('Veuillez corriger les erreurs dans le formulaire', 'error');
        
        // Scroll vers la première erreur
        const firstError = form.querySelector('.error');
        if (firstError) {
            firstError.scrollIntoView({behavior: 'smooth', block: 'center'});
            firstError.focus();
        }
    } else {
        // Afficher un indicateur de chargement
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = ' Chargement... <span class="spinner"></span>';
            submitBtn.disabled = true;
        }
    }
}