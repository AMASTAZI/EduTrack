 // Toggle password visibility
        const togglePassword = document.getElementById('togglePassword');
        const passwordField = document.getElementById('password');

        togglePassword.addEventListener('click', function() {
            const type = passwordField.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordField.setAttribute('type', type);
            
            // Toggle icon
            this.classList.toggle('fa-eye');
            this.classList.toggle('fa-eye-slash');
        });

        // Form validation
        const form = document.getElementById('loginForm');
        const emailField = document.getElementById('email');
        const passwordField2 = document.getElementById('password');

        function showError(fieldName, message) {
            const errorDiv = document.getElementById(`${fieldName}-error`);
            const field = document.getElementById(fieldName);
            if (errorDiv) {
                errorDiv.textContent = message;
                errorDiv.style.display = 'block';
            }
            field.style.borderColor = '#ef4444';
        }

        function clearError(fieldName) {
            const errorDiv = document.getElementById(`${fieldName}-error`);
            const field = document.getElementById(fieldName);
            if (errorDiv) {
                errorDiv.style.display = 'none';
            }
            field.style.borderColor = '#e5e7eb';
        }

        function validateEmail(email) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return emailRegex.test(email);
        }

        // Real-time validation
        emailField.addEventListener('blur', function() {
            if (!this.value.trim()) {
                showError('email', 'L\'email est obligatoire');
            } else if (!validateEmail(this.value)) {
                showError('email', 'Format d\'email invalide');
            } else {
                clearError('email');
            }
        });

        passwordField2.addEventListener('blur', function() {
            if (!this.value) {
                showError('password', 'Le mot de passe est obligatoire');
            } else if (this.value.length < 6) {
                showError('password', 'Le mot de passe doit contenir au moins 6 caractères');
            } else {
                clearError('password');
            }
        });

        // Form submission
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            let isValid = true;
            
            // Validate email
            if (!emailField.value.trim()) {
                showError('email', 'L\'email est obligatoire');
                isValid = false;
            } else if (!validateEmail(emailField.value)) {
                showError('email', 'Format d\'email invalide');
                isValid = false;
            } else {
                clearError('email');
            }
            
            // Validate password
            if (!passwordField2.value) {
                showError('password', 'Le mot de passe est obligatoire');
                isValid = false;
            } else if (passwordField2.value.length < 6) {
                showError('password', 'Le mot de passe doit contenir au moins 6 caractères');
                isValid = false;
            } else {
                clearError('password');
            }
            
            if (isValid) {
                // Loading animation
                const submitBtn = form.querySelector('.btn-primary');
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Connexion...';
                submitBtn.disabled = true;
                submitBtn.classList.add('loading');
                
                // Submit form
                setTimeout(() => {
                    // Soumettre le formulaire Django
                    form.submit();
                }, 1000);
            } else {
                // Scroll to first error
                const firstError = form.querySelector('.error-message[style*="block"]');
                if (firstError) {
                    firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        });

        // Clear errors on input
        emailField.addEventListener('input', () => clearError('email'));
        passwordField2.addEventListener('input', () => clearError('password'));