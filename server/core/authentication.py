from functools import lru_cache

import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from core.models import User

ACCESS_JWT_HEADER = "HTTP_CF_ACCESS_JWT_ASSERTION"
ACCESS_JWT_COOKIE = "CF_Authorization"


@lru_cache(maxsize=1)
def get_access_jwks_client():
    certs_url = f"https://{settings.CLOUDFLARE_ACCESS_TEAM_DOMAIN}/cdn-cgi/access/certs"
    return jwt.PyJWKClient(certs_url)


class CloudflareAccessAuthentication(BaseAuthentication):
    def authenticate(self, request):
        token = request.META.get(ACCESS_JWT_HEADER) or request.COOKIES.get(ACCESS_JWT_COOKIE)
        if not token:
            return None

        try:
            signing_key = get_access_jwks_client().get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=settings.CLOUDFLARE_ACCESS_AUD,
            )
        except jwt.PyJWTError as error:
            raise AuthenticationFailed(f"Invalid Cloudflare Access token: {error}") from error

        email = claims.get("email")
        if not email:
            raise AuthenticationFailed("Cloudflare Access token missing email claim")

        user, _ = User.objects.get_or_create(username=email, defaults={"email": email})
        return (user, claims)
