from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from core.services import drive


class DriveDatetimeTests(TestCase):
    @patch('core.services.drive.Credentials')
    def test_google_credentials_receive_naive_utc_expiry(self, credentials_factory):
        expiry = datetime(
            2026, 11, 11, 10, 0, tzinfo=timezone(timedelta(hours=5))
        )
        connection = SimpleNamespace(
            access_token='access',
            refresh_token='refresh',
            token_expiry=expiry,
        )

        drive.credentials(connection)

        self.assertEqual(
            credentials_factory.call_args.kwargs['expiry'],
            datetime(2026, 11, 11, 5, 0),
        )
        self.assertIsNone(credentials_factory.call_args.kwargs['expiry'].tzinfo)

    @patch('core.services.drive.Credentials')
    def test_naive_google_expiry_remains_naive_utc(self, credentials_factory):
        expiry = datetime(2026, 11, 11, 5, 0)
        connection = SimpleNamespace(
            access_token='access',
            refresh_token='refresh',
            token_expiry=expiry,
        )

        drive.credentials(connection)

        self.assertEqual(credentials_factory.call_args.kwargs['expiry'], expiry)
        self.assertIsNone(credentials_factory.call_args.kwargs['expiry'].tzinfo)

    def test_drive_timestamp_comparison_normalizes_to_utc(self):
        utc_time = datetime(2026, 11, 11, 5, 0, tzinfo=timezone.utc)
        naive_utc_time = datetime(2026, 11, 11, 5, 0)

        self.assertEqual(drive._as_utc(utc_time), drive._as_utc(naive_utc_time))
