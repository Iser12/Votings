document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('resetReqForm');
  const btn = document.getElementById('resetReqBtn');

  function isEmail(s){ return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s); }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(form);

    const email = form.email.value.trim().toLowerCase();
    const errors = {};
    if (!email || !isEmail(email)) errors.email = ['Введите корректный email'];
    if (Object.keys(errors).length){
      window.api.showErrors(form, errors);
      return;
    }

    btn.disabled = true;
    btn.textContent = 'Отправляем...';

    try{
      await window.api.request('/api/auth/password-reset/request/', {
        method:'POST',
        data:{email},
        json:false
      });
      window.api.toast('Код отправлен (в dev — смотри консоль сервера)', 'ok');
      window.location.href = '/auth/password-reset/confirm/';
    }catch(err){
      const payload = err.payload || {};
      window.api.showErrors(form, payload.errors || {'__all__':['Ошибка']});
      window.api.toast('Не удалось отправить код', 'error');
    }finally{
      btn.disabled = false;
      btn.textContent = 'Отправить код';
    }
  });
});
