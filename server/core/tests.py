import time
from unittest.mock import patch

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.test import RequestFactory, TestCase, override_settings
from rest_framework.exceptions import AuthenticationFailed

from core.authentication import ACCESS_JWT_COOKIE, ACCESS_JWT_HEADER, CloudflareAccessAuthentication, get_access_jwks_client
from core.models import User


def generate_rsa_keypair():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return private_pem, public_pem


class FakeSigningKey:
    def __init__(self, key):
        self.key = key


class FakeJWKSClient:
    def __init__(self, key):
        self.signing_key = FakeSigningKey(key)

    def get_signing_key_from_jwt(self, token):
        return self.signing_key


@override_settings(
    CLOUDFLARE_ACCESS_TEAM_DOMAIN="testteam.cloudflareaccess.com",
    CLOUDFLARE_ACCESS_AUD="test-audience",
)
class CloudflareAccessAuthenticationTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.private_pem, self.public_pem = generate_rsa_keypair()
        self.authentication = CloudflareAccessAuthentication()

    def sign_token(self, claims, private_pem=None):
        return jwt.encode(claims, private_pem or self.private_pem, algorithm="RS256")

    def build_request(self, token=None, via_cookie=False):
        request = self.factory.get("/")
        if token and via_cookie:
            request.COOKIES[ACCESS_JWT_COOKIE] = token
        elif token:
            request.META[ACCESS_JWT_HEADER] = token
        return request

    def test_returns_none_when_no_token_is_present(self):
        request = self.build_request()
        self.assertIsNone(self.authentication.authenticate(request))

    @patch("core.authentication.get_access_jwks_client")
    def test_creates_and_returns_a_user_for_a_valid_token(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        token = self.sign_token({"email": "shopper@example.com", "aud": "test-audience"})
        request = self.build_request(token=token)

        user, claims = self.authentication.authenticate(request)

        self.assertEqual(user.username, "shopper@example.com")
        self.assertEqual(user.email, "shopper@example.com")
        self.assertEqual(claims["email"], "shopper@example.com")
        self.assertEqual(User.objects.count(), 1)

    @patch("core.authentication.get_access_jwks_client")
    def test_reuses_the_existing_user_on_a_repeat_request(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        existing_user = User.objects.create(username="shopper@example.com", email="shopper@example.com")
        token = self.sign_token({"email": "shopper@example.com", "aud": "test-audience"})
        request = self.build_request(token=token)

        user, _ = self.authentication.authenticate(request)

        self.assertEqual(user.pk, existing_user.pk)
        self.assertEqual(User.objects.count(), 1)

    @patch("core.authentication.get_access_jwks_client")
    def test_reads_the_token_from_the_cookie_when_the_header_is_absent(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        token = self.sign_token({"email": "shopper@example.com", "aud": "test-audience"})
        request = self.build_request(token=token, via_cookie=True)

        user, _ = self.authentication.authenticate(request)

        self.assertEqual(user.username, "shopper@example.com")

    @patch("core.authentication.get_access_jwks_client")
    def test_rejects_a_token_with_the_wrong_audience(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        token = self.sign_token({"email": "shopper@example.com", "aud": "someone-elses-app"})
        request = self.build_request(token=token)

        with self.assertRaises(AuthenticationFailed):
            self.authentication.authenticate(request)

    @patch("core.authentication.get_access_jwks_client")
    def test_rejects_a_token_signed_with_the_wrong_key(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        other_private_pem, _ = generate_rsa_keypair()
        token = self.sign_token(
            {"email": "shopper@example.com", "aud": "test-audience"},
            private_pem=other_private_pem,
        )
        request = self.build_request(token=token)

        with self.assertRaises(AuthenticationFailed):
            self.authentication.authenticate(request)

    @patch("core.authentication.get_access_jwks_client")
    def test_rejects_an_expired_token(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        expired_at = int(time.time()) - 3600
        token = self.sign_token({"email": "shopper@example.com", "aud": "test-audience", "exp": expired_at})
        request = self.build_request(token=token)

        with self.assertRaises(AuthenticationFailed):
            self.authentication.authenticate(request)

    @patch("core.authentication.get_access_jwks_client")
    def test_rejects_a_token_missing_the_email_claim(self, get_jwks_client):
        get_jwks_client.return_value = FakeJWKSClient(self.public_pem)
        token = self.sign_token({"aud": "test-audience"})
        request = self.build_request(token=token)

        with self.assertRaises(AuthenticationFailed):
            self.authentication.authenticate(request)


@override_settings(CLOUDFLARE_ACCESS_TEAM_DOMAIN="testteam.cloudflareaccess.com")
class GetAccessJwksClientTests(TestCase):
    def setUp(self):
        get_access_jwks_client.cache_clear()
        self.addCleanup(get_access_jwks_client.cache_clear)

    @patch("core.authentication.jwt.PyJWKClient")
    def test_builds_a_jwks_client_for_the_configured_team_domains_certs_endpoint(self, pyjwk_client_cls):
        get_access_jwks_client()

        pyjwk_client_cls.assert_called_once_with("https://testteam.cloudflareaccess.com/cdn-cgi/access/certs")

    @patch("core.authentication.jwt.PyJWKClient")
    def test_reuses_the_cached_client_on_repeat_calls(self, pyjwk_client_cls):
        get_access_jwks_client()
        get_access_jwks_client()

        pyjwk_client_cls.assert_called_once()
