 // Éléments du formulaire
        const form = document.getElementById('inscriptionForm');
        const inputs = {
            nom: document.getElementById('nom'),
            prenom: document.getElementById('prenom'),
            telephone: document.getElementById('telephone'),
            email: document.getElementById('email'),
            mot_de_passe: document.getElementById('mot_de_passe'),
            confirmer_mot_de_passe: document.getElementById('confirmer_mot_de_passe')
        };

        // Fonctions de validation
        function showError(fieldName, message) {
            const errorDiv = document.getElementById(`${fieldName}-error`);
            const successDiv = document.getElementById(`${fieldName}-success`);
            if (errorDiv) {
                errorDiv.textContent = message;
                errorDiv.style.display = 'block';
            }
            if (successDiv) {
                successDiv.style.display = 'none';
            }
            inputs[fieldName].style.borderColor = '#ef4444';
        }

        function showSuccess(fieldName, message = '') {
            const errorDiv = document.getElementById(`${fieldName}-error`);
            const successDiv = document.getElementById(`${fieldName}-success`);
            if (errorDiv) {
                errorDiv.style.display = 'none';
            }
            if (successDiv && message) {
                successDiv.textContent = message;
                successDiv.style.display = 'block';
            }
            inputs[fieldName].style.borderColor = '#10b981';
        }

        function clearValidation(fieldName) {
            const errorDiv = document.getElementById(`${fieldName}-error`);
            const successDiv = document.getElementById(`${fieldName}-success`);
            if (errorDiv) errorDiv.style.display = 'none';
            if (successDiv) successDiv.style.display = 'none';
            inputs[fieldName].style.borderColor = '#e5e7eb';
        }

        // Validation du nom et prénom
        function validateName(value, fieldName) {
            if (!value.trim()) {
                showError(fieldName, 'Ce champ est obligatoire');
                return false;
            }
            if (value.trim().length < 2) {
                showError(fieldName, 'Doit contenir au moins 2 caractères');
                return false;
            }
            if (!/^[a-zA-ZÀ-ÿ\s-']+$/.test(value.trim())) {
                showError(fieldName, 'Caractères non valides détectés');
                return false;
            }
            clearValidation(fieldName);
            return true;
        }

        // Validation du téléphone
        function validatePhone(value) {
            if (!value.trim()) {
                showError('telephone', 'Le numéro de téléphone est obligatoire');
                return false;
            }
            const phoneRegex = /^(\+237|237)?\s?[67]\d{8}$/;
            if (!phoneRegex.test(value.replace(/\s/g, ''))) {
                showError('telephone', 'Format invalide (ex: +237 6XX XXX XXX)');
                return false;
            }
            clearValidation('telephone');
            return true;
        }

        // Validation de l'email
        function validateEmail(value) {
            if (!value.trim()) {
                showError('email', 'L\'email est obligatoire');
                return false;
            }
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(value)) {
                showError('email', 'Format d\'email invalide');
                return false;
            }
            clearValidation('email');
            return true;
        }

        // Validation de la force du mot de passe
        function checkPasswordStrength(password) {
            const strengthBar = document.getElementById('password-strength');
            let score = 0;
            
            if (password.length >= 8) score++;
            if (/[a-z]/.test(password)) score++;
            if (/[A-Z]/.test(password)) score++;
            if (/[0-9]/.test(password)) score++;
            if (/[^A-Za-z0-9]/.test(password)) score++;

            strengthBar.className = 'password-strength';
            if (score < 3) {
                strengthBar.classList.add('strength-weak');
            } else if (score < 5) {
                strengthBar.classList.add('strength-medium');
            } else {
                strengthBar.classList.add('strength-strong');
            }

            return score >= 3;
        }

        // Validation du mot de passe
        function validatePassword(value) {
            if (!value) {
                showError('mot_de_passe', 'Le mot de passe est obligatoire');
                return false;
            }
            if (value.length < 8) {
                showError('mot_de_passe', 'Le mot de passe doit contenir au moins 8 caractères');
                return false;
            }
            if (!checkPasswordStrength(value)) {
                showError('mot_de_passe', 'Mot de passe trop faible (utilisez majuscules, chiffres, symboles)');
                return false;
            }
            clearValidation('mot_de_passe');
            return true;
        }

        // Validation de la confirmation du mot de passe
        function validatePasswordConfirm(value, originalPassword) {
            if (!value) {
                showError('confirmer_mot_de_passe', 'Veuillez confirmer votre mot de passe');
                return false;
            }
            if (value !== originalPassword) {
                showError('confirmer_mot_de_passe', 'Les mots de passe ne correspondent pas');
                return false;
            }
            showSuccess('confirmer_mot_de_passe', 'Les mots de passe correspondent ✓');
            return true;
        }

        // Événements en temps réel
        inputs.nom.addEventListener('blur', (e) => validateName(e.target.value, 'nom'));
        inputs.prenom.addEventListener('blur', (e) => validateName(e.target.value, 'prenom'));
        inputs.telephone.addEventListener('blur', (e) => validatePhone(e.target.value));
        inputs.email.addEventListener('blur', (e) => validateEmail(e.target.value));
        inputs.mot_de_passe.addEventListener('input', (e) => {
            checkPasswordStrength(e.target.value);
            if (inputs.confirmer_mot_de_passe.value) {
                validatePasswordConfirm(inputs.confirmer_mot_de_passe.value, e.target.value);
            }
        });
        inputs.confirmer_mot_de_passe.addEventListener('input', (e) => {
            validatePasswordConfirm(e.target.value, inputs.mot_de_passe.value);
        });

        // Validation du formulaire à la soumission
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            
            let isValid = true;
            
            // Validation de tous les champs
            if (!validateName(inputs.nom.value, 'nom')) isValid = false;
            if (!validateName(inputs.prenom.value, 'prenom')) isValid = false;
            if (!validatePhone(inputs.telephone.value)) isValid = false;
            if (!validateEmail(inputs.email.value)) isValid = false;
            if (!validatePassword(inputs.mot_de_passe.value)) isValid = false;
            if (!validatePasswordConfirm(inputs.confirmer_mot_de_passe.value, inputs.mot_de_passe.value)) isValid = false;

            if (isValid) {
                // Animation du bouton
                const submitBtn = form.querySelector('.btn-primary');
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Inscription en cours...';
                submitBtn.disabled = true;
                
                // Soumettre le formulaire
                form.submit();
            } else {
                // Scroll vers le premier champ avec erreur
                const firstError = form.querySelector('.error-message[style*="block"]');
                if (firstError) {
                    firstError.previousElementSibling.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });

        // Animation d'entrée pour les champs
        const formGroups = document.querySelectorAll('.form-group');
        formGroups.forEach((group, index) => {
            group.style.opacity = '0';
            group.style.transform = 'translateY(20px)';
            setTimeout(() => {
                group.style.transition = 'all 0.3s ease';
                group.style.opacity = '1';
                group.style.transform = 'translateY(0)';
            }, index * 100);
        });