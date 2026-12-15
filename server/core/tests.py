from django.test import TestCase

from core.models import User


class UserModelTests(TestCase):
    def test_creates_user_with_username(self):
        user = User.objects.create_user(username="shopper", email="shopper@example.com")
        self.assertEqual(user.username, "shopper")
        self.assertEqual(user.email, "shopper@example.com")
