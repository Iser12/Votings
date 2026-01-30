document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('registerForm');
  const btn = document.getElementById('registerBtn');

  function isEmail(s) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s); }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(form);

    const data = {
      username: form.username.value.trim(),
      email: form.email.value.trim().toLowerCase(),
      first_name: (form.first_name.value || '').trim(),
      last_name: (form.last_name.value || '').trim(),
      password1: form.password1.value,
      password2: form.password2.value,
    };

    const errors = {};
    if (!data.username || data.username.length < 3) errors.username = ['Минимум 3 символа'];
    if (!data.email || !isEmail(data.email)) errors.email = ['Введите корректный email'];
    if (!data.password1 || data.password1.length < 8) errors.password1 = ['Пароль минимум 8 символов'];
    if (data.password1 !== data.password2) errors.password2 = ['Пароли не совпадают'];

    if (Object.keys(errors).length) {
      window.api.showErrors(form, errors);
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Создаём аккаунт...';

    try {
      await window.api.request('/api/auth/register/', {
        method: 'POST',
        data,
        json: false
      });
      window.api.toast('Аккаунт создан', 'ok');
      window.location.href = '/';
    } catch (err) {
      const payload = err.payload || {};
      window.api.showErrors(form, payload.errors || { '__all__': ['Ошибка регистрации'] });
      window.api.toast('Не удалось зарегистрироваться', 'error');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Зарегистрироваться';
    }
  });
});
