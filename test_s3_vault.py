import unittest
from unittest.mock import MagicMock
from pathlib import Path
from tempfile import TemporaryDirectory
from src.s3_vault import upload, presign

class VaultTests(unittest.TestCase):
    def test_upload_uses_filename_as_default_key(self):
        s3 = MagicMock()
        with TemporaryDirectory() as folder:
            file = Path(folder) / "demo.txt"
            file.write_text("sample")
            upload(s3, "example-bucket", str(file))
        self.assertEqual(s3.upload_file.call_args.args[1:], ("example-bucket", "demo.txt"))

    def test_presign_generates_temporary_get_url(self):
        s3 = MagicMock()
        s3.generate_presigned_url.return_value = "https://example.invalid"
        self.assertEqual(presign(s3, "example-bucket", "demo.txt", 120), "https://example.invalid")
        s3.generate_presigned_url.assert_called_once()

if __name__ == "__main__":
    unittest.main()
