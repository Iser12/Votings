document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('loginForm');
  const btn = document.getElementById('loginBtn');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(form);

    const username_or_email = form.username_or_email.value.trim();
    const password = form.password.value;

    // client validation
    const errors = {};
    if (!username_or_email) errors.username_or_email = ['Введите логин или email'];
    if (!password || password.length < 8) errors.password = ['Пароль минимум 8 символов'];
    if (Object.keys(errors).length){
      window.api.showErrors(form, errors);
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Входим...';

    try{
      await window.api.request('/api/auth/login/', {
        method: 'POST',
        data: {username_or_email, password},
        json: false
      });
      window.location.href = '/';
    }catch(err){
      const payload = err.payload || {};
      window.api.showErrors(form, payload.errors || {'__all__':['Ошибка входа']});
      window.api.toast('Не удалось войти', 'error');
    }finally{
      btn.disabled = false;
      btn.textContent = 'Войти';
    }
  });
});
