from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from core.services.drive import _drive_folder_id, ensure_subject_folder


class DriveFolderTests(TestCase):
    def test_extracts_folder_id_from_drive_folder_url(self):
        self.assertEqual(
            _drive_folder_id('https://drive.google.com/drive/folders/1XaRorIB4SJIrp771Bkp2jIuw0whKA36l'),
            '1XaRorIB4SJIrp771Bkp2jIuw0whKA36l',
        )

    def test_extracts_folder_id_from_drive_open_link(self):
        self.assertEqual(
            _drive_folder_id('https://drive.google.com/open?id=root-folder'),
            'root-folder',
        )

    def test_preserves_raw_folder_id(self):
        self.assertEqual(_drive_folder_id('root-folder'), 'root-folder')

    def test_rejects_non_folder_drive_url(self):
        with self.assertRaisesRegex(ValueError, 'folder ID or a Google Drive folder URL'):
            _drive_folder_id('https://drive.google.com/drive/my-drive')

    def test_creates_missing_semester_and_subject_folders(self):
        connection = SimpleNamespace(root_folder_id='root-folder')
        subject = SimpleNamespace(
            drive_folder_id='',
            name="Programming Fundamentals (CC-112)",
            semester=SimpleNamespace(name='Semester 2'),
            save=Mock(),
        )
        service = Mock()
        files = service.files.return_value
        files.list.side_effect = [
            Mock(execute=Mock(return_value={'files': []})),
            Mock(execute=Mock(return_value={'files': []})),
        ]
        files.create.side_effect = [
            Mock(execute=Mock(return_value={'id': 'semester-folder'})),
            Mock(execute=Mock(return_value={'id': 'subject-folder'})),
        ]

        folder_id = ensure_subject_folder(connection, subject, service)

        self.assertEqual(folder_id, 'subject-folder')
        self.assertEqual(subject.drive_folder_id, 'subject-folder')
        subject.save.assert_called_once_with(update_fields=['drive_folder_id'])
        self.assertEqual(
            [call.kwargs['body']['parents'] for call in files.create.call_args_list],
            [['root-folder'], ['semester-folder']],
        )

    def test_creates_folders_under_id_from_configured_drive_url(self):
        connection = SimpleNamespace(
            root_folder_id='https://drive.google.com/drive/folders/root-folder'
        )
        subject = SimpleNamespace(
            drive_folder_id='',
            name='Programming Fundamentals (CC-112)',
            semester=SimpleNamespace(name='Semester 2'),
            save=Mock(),
        )
        service = Mock()
        files = service.files.return_value
        files.list.side_effect = [
            Mock(execute=Mock(return_value={'files': []})),
            Mock(execute=Mock(return_value={'files': []})),
        ]
        files.create.side_effect = [
            Mock(execute=Mock(return_value={'id': 'semester-folder'})),
            Mock(execute=Mock(return_value={'id': 'subject-folder'})),
        ]

        ensure_subject_folder(connection, subject, service)

        self.assertEqual(files.create.call_args_list[0].kwargs['body']['parents'], ['root-folder'])

    def test_reuses_existing_drive_folders(self):
        connection = SimpleNamespace(root_folder_id='root-folder')
        subject = SimpleNamespace(
            drive_folder_id='',
            name='Programming Fundamentals (CC-112)',
            semester=SimpleNamespace(name='Semester 2'),
            save=Mock(),
        )
        service = Mock()
        service.files.return_value.list.side_effect = [
            Mock(execute=Mock(return_value={'files': [{'id': 'semester-folder'}]})),
            Mock(execute=Mock(return_value={'files': [{'id': 'subject-folder'}]})),
        ]

        folder_id = ensure_subject_folder(connection, subject, service)

        self.assertEqual(folder_id, 'subject-folder')
        service.files.return_value.create.assert_not_called()
        subject.save.assert_called_once_with(update_fields=['drive_folder_id'])

    @patch.dict('os.environ', {'GOOGLE_DRIVE_ROOT_FOLDER_ID': ''})
    def test_requires_a_configured_drive_root(self):
        connection = SimpleNamespace(root_folder_id='')
        subject = SimpleNamespace(drive_folder_id='', name='Subject')

        with self.assertRaisesRegex(ValueError, 'shared Drive root folder ID'):
            ensure_subject_folder(connection, subject, Mock())

class DriveUploadModeTests(TestCase):
    @patch('core.services.drive.MediaFileUpload')
    @patch('core.services.drive.ensure_subject_folder',return_value='subject-folder')
    @patch('core.services.drive.os.path.getsize',return_value=1024)
    def test_small_file_upload_is_non_resumable(self, size, ensure_folder, media_upload):
        from types import SimpleNamespace
        from core.services.drive import publish_submission
        from unittest.mock import Mock
        service=Mock()
        service.files.return_value.create.return_value.execute.return_value={'id':'drive-id','name':'small.txt'}
        sub=SimpleNamespace(pk=123,file=SimpleNamespace(path='/tmp/small.txt'),original_name='small.txt',subject=SimpleNamespace())
        with patch('core.services.drive._persist_refreshed_credentials'):
            publish_submission(SimpleNamespace(),sub,service=service)
        self.assertFalse(media_upload.call_args.kwargs['resumable'])
        self.assertNotIn('chunksize',media_upload.call_args.kwargs)

    def test_refreshed_drive_token_is_persisted_as_naive_utc(self):
        from types import SimpleNamespace
        from datetime import datetime, timezone
        from core.services.drive import _persist_refreshed_credentials
        from unittest.mock import Mock
        service=SimpleNamespace(_unimind_credentials=SimpleNamespace(token='new-token',expiry=datetime(2026,1,1,tzinfo=timezone.utc)),_unimind_connection_id=42)
        with patch('core.services.drive.DriveConnection.objects.filter') as filtered:
            _persist_refreshed_credentials(service)
        update=filtered.return_value.update.call_args.kwargs
        self.assertEqual(update['access_token'],'new-token')
        self.assertIsNone(update['token_expiry'].tzinfo)

    def test_drive_service_persists_credentials_when_refresh_runs(self):
        from types import SimpleNamespace
        from datetime import datetime, timezone
        from core.services import drive
        creds=SimpleNamespace(token='old-token',expiry=None)
        def refresh(request):
            creds.token='refreshed-token'
            creds.expiry=datetime(2026,1,2,tzinfo=timezone.utc)
        creds.refresh=refresh
        with patch('core.services.drive.credentials',return_value=creds), patch('core.services.drive.build',return_value=SimpleNamespace()) as build, patch('core.services.drive.DriveConnection.objects.filter') as filtered:
            service=drive.drive_service(SimpleNamespace(pk=7))
            service._unimind_credentials.refresh(object())
        update=filtered.return_value.update.call_args.kwargs
        self.assertEqual(update['access_token'],'refreshed-token')
        self.assertIsNone(update['token_expiry'].tzinfo)
