from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UserProfile


class RegistrationTests(TestCase):
	def test_api_register_creates_user_and_profile(self):
		url = reverse('api_register')
		data = {
			'username': 'testuser',
			'email': 'test@example.com',
			'first_name': 'Test',
			'last_name': 'User',
			'password1': 's3cur3pass!',
			'password2': 's3cur3pass!',
		}
		response = self.client.post(url, data)
		self.assertEqual(response.status_code, 200)
		self.assertTrue(User.objects.filter(username='testuser').exists())
		user = User.objects.get(username='testuser')
		# profile should be created by RegisterForm.save()
		self.assertTrue(hasattr(user, 'profile'))
		self.assertIsInstance(user.profile, UserProfile)
