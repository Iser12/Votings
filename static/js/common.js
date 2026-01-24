(function () {
  function getCookie(name) {
    const m = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
    return m ? decodeURIComponent(m[2]) : null;
  }

  function toast(msg, type) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.hidden = false;
    el.textContent = msg;
    el.style.borderColor = type === 'error' ? 'rgba(255,107,107,.45)' : 'rgba(81,207,102,.45)';
    el.style.background = type === 'error' ? 'rgba(255,107,107,.10)' : 'rgba(81,207,102,.10)';
    clearTimeout(el.__t);
    el.__t = setTimeout(() => { el.hidden = true; }, 3500);
  }

  async function request(url, { method = 'GET', data = null, json = true } = {}) {
    const headers = {};

    // ✅ Django CSRF
    const csrftoken = getCookie('csrftoken');
    if (csrftoken) headers['X-CSRFToken'] = csrftoken;

    let body = null;

    // FormData: НЕ ставим Content-Type (браузер сам поставит boundary)
    if (data instanceof FormData) {
      body = data;
    } else if (data && json) {
      headers['Content-Type'] = 'application/json;charset=UTF-8';
      body = JSON.stringify(data);
    } else if (data) {
      headers['Content-Type'] = 'application/x-www-form-urlencoded;charset=UTF-8';
      body = new URLSearchParams(data).toString();
    }

    const res = await fetch(url, {
      method,
      headers,
      body,
      credentials: 'same-origin' // важно для cookie/сессии/CSRF
    });

    const ct = (res.headers.get('content-type') || '').toLowerCase();
    let payload;

    // пытаемся корректно распарсить ответ
    try {
      if (ct.includes('application/json')) payload = await res.json();
      else payload = await res.text();
    } catch (e) {
      payload = null;
    }

    if (!res.ok) {
      const err = new Error('Request failed');
      err.status = res.status;
      err.payload = payload;

      // удобная подсказка для CSRF
      if (res.status === 403) {
        // Django CSRF может вернуть HTML, а не JSON
        err.payload = err.payload && typeof err.payload === 'object'
          ? err.payload
          : { errors: { '__all__': ['CSRF: обнови страницу (Ctrl+F5) и попробуй снова'] } };
      }

      throw err;
    }

    return payload;
  }

  function clearErrors(form) {
    form.querySelectorAll('.err').forEach(n => n.remove());
  }

  function showErrors(form, errors) {
    // errors: { field: [..] }
    for (const [field, msgs] of Object.entries(errors || {})) {
      const msg = Array.isArray(msgs) ? msgs.join(' ') : String(msgs || 'Ошибка');

      const node = document.createElement('div');
      node.className = 'err';
      node.textContent = msg || 'Ошибка';

      if (field === '__all__') {
        form.prepend(node);
        continue;
      }
      const input = form.querySelector(`[name="${field}"]`);
      if (input) input.insertAdjacentElement('afterend', node);
      else form.append(node);
    }
  }

  window.api = {
    toast,
    request,
    clearErrors,
    showErrors,
    logout: async function () {
      try {
        await request('/api/auth/logout/', { method: 'POST', json: false });
      } finally {
        window.location.href = '/auth/login/';
      }
    }
  };
})();
