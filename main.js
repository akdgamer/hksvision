// Mobile navigation toggle
(function () {
    const nav = document.querySelector('.nav');
    const toggle = document.querySelector('.nav-toggle');
    if (!nav || !toggle) return;

    toggle.addEventListener('click', function () {
        const open = nav.classList.toggle('open');
        toggle.setAttribute('aria-expanded', String(open));
    });
})();

// Contact form: submit to Formspree, then show the success panel
(function () {
    const form = document.getElementById('contact-form');
    const success = document.getElementById('form-success');
    if (!form || !success) return;

    const submitButton = form.querySelector('button[type="submit"]');
    const submitLabel = submitButton.querySelector('.btn-label');
    const errorMessage = form.querySelector('.form-error');
    const resetButton = document.getElementById('form-reset');

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        errorMessage.hidden = true;
        submitButton.disabled = true;
        submitLabel.textContent = 'Sending…';

        fetch(form.action, {
            method: 'POST',
            body: new FormData(form),
            headers: { 'Accept': 'application/json' }
        })
            .then(function (response) {
                if (!response.ok) throw new Error('Request failed');
                form.reset();
                form.hidden = true;
                success.hidden = false;
                success.querySelector('.form-success-title').focus();
            })
            .catch(function () {
                errorMessage.hidden = false;
            })
            .finally(function () {
                submitButton.disabled = false;
                submitLabel.textContent = 'Send Message';
            });
    });

    resetButton.addEventListener('click', function () {
        success.hidden = true;
        form.hidden = false;
        form.querySelector('input').focus();
    });
})();
