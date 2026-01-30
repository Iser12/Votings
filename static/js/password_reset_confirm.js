document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('resetConfForm');
  const btn = document.getElementById('resetConfBtn');

  function isEmail(s) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s); }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(form);

    const email = form.email.value.trim().toLowerCase();
    const code = form.code.value.trim();
    const new_password1 = form.new_password1.value;
    const new_password2 = form.new_password2.value;

    const errors = {};
    if (!email || !isEmail(email)) errors.email = ['Введите корректный email'];
    if (!code || code.length !== 6) errors.code = ['Код — 6 цифр'];
    if (!new_password1 || new_password1.length < 8) errors.new_password1 = ['Пароль минимум 8 символов'];
    if (new_password1 !== new_password2) errors.new_password2 = ['Пароли не совпадают'];

    if (Object.keys(errors).length) {
      window.api.showErrors(form, errors);
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Сохраняем...';

    try {
      await window.api.request('/api/auth/password-reset/confirm/', {
        method: 'POST',
        data: { email, code, new_password1, new_password2 },
        json: false
      });
      window.api.toast('Пароль изменён', 'ok');
      window.location.href = '/login/';
    } catch (err) {
      const payload = err.payload || {};
      window.api.showErrors(form, payload.errors || { '__all__': ['Ошибка'] });
      window.api.toast('Не удалось сменить пароль', 'error');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Сменить пароль';
    }
  });
});
