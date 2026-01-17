 function togglePassword(fieldId) {
   const field = document.getElementById(fieldId);
   const icon = field.nextElementSibling.querySelector('i');

   if (field.type === 'password') {
     field.type = 'text';
     icon.classList.remove('fa-eye');
     icon.classList.add('fa-eye-slash');
   } else {
     field.type = 'password';
     icon.classList.remove('fa-eye-slash');
     icon.classList.add('fa-eye');
   }
 }
 // Навигация между блоками
 document.querySelectorAll('.sidebar-menu a').forEach(link => {
   link.addEventListener('click', function(e) {
     e.preventDefault();

     document.querySelectorAll('.sidebar-menu a').forEach(a => a.classList.remove('active'));
     document.querySelectorAll('.content-section').forEach(section => section.classList.remove('active'));

     this.classList.add('active');

     const sectionId = this.getAttribute('data-section') + '-section';
     document.getElementById(sectionId).classList.add('active');
   });
 });

 document.getElementById('securityForm').addEventListener('submit', function(e) {
   e.preventDefault();
   const newPass = document.getElementById('newPassword').value;
   const confirmPass = document.getElementById('confirmPassword').value;

   if (newPass !== confirmPass) {
     alert('Пароли не совпадают!');
     return;
   }

   alert('Пароль изменен успешно!');
   this.reset();
 });
const status = document.getElementById("status");
const usernameEl = document.getElementById("username");

function setError(msg) {
  if (status) status.innerText = "Ошибка: " + msg;
}

fetch('/api/profile/')
  .then(r => r.json())
  .then(data => {
    if (usernameEl) usernameEl.innerText = data.username;
  })
  .catch(() => setError("Не удалось загрузить профиль"));

