document.addEventListener('DOMContentLoaded', () => {
  const profileForm = document.getElementById('profileForm');
  const saveBtn = document.getElementById('saveProfileBtn');
  const profileStatus = document.getElementById('profileStatus');

  const avatarForm = document.getElementById('avatarForm');
  const avatarInput = document.getElementById('avatarInput');
  const uploadBtn = document.getElementById('uploadAvatarBtn');
  const avatarStatus = document.getElementById('avatarStatus');
  const avatarImg = document.getElementById('avatarImg');
  const usernameText = document.getElementById('usernameText');

  function setStatus(el, msg, ok) {
    el.textContent = msg || '';
    el.className = ok ? 'ok' : 'err';
    if (!msg) el.className = 'help';
  }

  async function loadProfile() {
    profileStatus.textContent = 'Загружаю...';
    profileStatus.className = 'help';
    try {
      const res = await window.api.request('/api/profile/', { method: 'GET' });
      const data = res.data;

      profileForm.first_name.value = data.first_name || '';
      profileForm.last_name.value = data.last_name || '';
      profileForm.email.value = data.email || '';
      profileForm.phone.value = data.phone || '';

      usernameText.textContent = data.username || '—';

      avatarImg.src = data.avatar || 'data:image/svg+xml;utf8,' + encodeURIComponent(
        `<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200">
           <rect width="100%" height="100%" fill="#121623"/>
           <text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" fill="#aeb8d6" font-size="22" font-family="Arial">no avatar</text>
         </svg>`
      );

      setStatus(profileStatus, '', true);
    } catch (e) {
      setStatus(profileStatus, 'Не удалось загрузить профиль', false);
    }
  }

  profileForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(profileForm);

    const data = {
      first_name: profileForm.first_name.value.trim(),
      last_name: profileForm.last_name.value.trim(),
      email: profileForm.email.value.trim().toLowerCase(),
      phone: profileForm.phone.value.trim(),
    };

    // client validation
    const errors = {};
    if (!data.email) errors.email = ['Email обязателен'];
    if (Object.keys(errors).length) {
      window.api.showErrors(profileForm, errors);
      return;
    }

    saveBtn.disabled = true;
    saveBtn.textContent = 'Сохраняю...';
    setStatus(profileStatus, '', true);

    try {
      await window.api.request('/api/profile/', { method: 'POST', data, json: false });
      window.api.toast('Профиль обновлён', 'ok');
      setStatus(profileStatus, 'Сохранено', true);
    } catch (err) {
      const payload = err.payload || {};
      window.api.showErrors(profileForm, payload.errors || { '__all__': ['Ошибка сохранения'] });
      window.api.toast('Не удалось сохранить', 'error');
      setStatus(profileStatus, 'Ошибка', false);
    } finally {
      saveBtn.disabled = false;
      saveBtn.textContent = 'Сохранить';
    }
  });

  avatarForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    window.api.clearErrors(avatarForm);

    const file = avatarInput.files && avatarInput.files[0];
    const errors = {};
    if (!file) errors.avatar = ['Выберите файл'];

    const allowed = ['image/jpeg', 'image/png', 'image/webp'];
    if (file && !allowed.includes(file.type)) errors.avatar = ['Только JPG/PNG/WEBP'];
    const max = 2 * 1024 * 1024;
    if (file && file.size > max) errors.avatar = ['Максимум 2MB'];

    if (Object.keys(errors).length) {
      window.api.showErrors(avatarForm, errors);
      return;
    }

    uploadBtn.disabled = true;
    uploadBtn.textContent = 'Загружаю...';
    setStatus(avatarStatus, '', true);

    try {
      const fd = new FormData();
      fd.append('avatar', file);
      const res = await window.api.request('/api/profile/avatar/', { method: 'POST', data: fd });
      if (res.avatar) avatarImg.src = res.avatar;
      window.api.toast('Аватар обновлён', 'ok');
      setStatus(avatarStatus, 'Готово', true);
    } catch (err) {
      const payload = err.payload || {};
      window.api.showErrors(avatarForm, payload.errors || { '__all__': ['Ошибка загрузки'] });
      window.api.toast('Не удалось загрузить', 'error');
      setStatus(avatarStatus, 'Ошибка', false);
    } finally {
      uploadBtn.disabled = false;
      uploadBtn.textContent = 'Загрузить';
    }
  });

  loadProfile();
});
