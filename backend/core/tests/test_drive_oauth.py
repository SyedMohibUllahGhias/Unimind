import os
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from core.services import drive


class DriveOAuthTests(TestCase):
    @patch('core.services.drive.settings.DEBUG', True)
    @patch.dict(
        os.environ,
        {
            'GOOGLE_OAUTH_CLIENT_ID': 'client-id',
            'GOOGLE_OAUTH_CLIENT_SECRET': 'client-secret',
            'GOOGLE_OAUTH_REDIRECT_URI': 'http://localhost:8000/api/integrations/google/callback/',
            'OAUTHLIB_INSECURE_TRANSPORT': '1',
        },
    )
    def test_code_verifier_is_reused_when_completing_flow(self):
        authorization_flow = drive.oauth_flow()
        authorization_url, returned_state = authorization_flow.authorization_url(
            state='expected-state'
        )
        self.assertEqual(returned_state, 'expected-state')
        self.assertIn('code_challenge', parse_qs(urlparse(authorization_url).query))

        callback_flow = drive.oauth_flow(
            code_verifier=authorization_flow.code_verifier
        )
        with patch.object(callback_flow.oauth2session, 'fetch_token') as fetch_token:
            callback_flow.fetch_token(
                authorization_response=(
                    'http://localhost:8000/api/integrations/google/callback/'
                    '?code=authorization-code&state=expected-state'
                )
            )

        self.assertEqual(
            fetch_token.call_args.kwargs['code_verifier'],
            authorization_flow.code_verifier,
        )
