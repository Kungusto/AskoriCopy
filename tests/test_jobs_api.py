import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from src.main import Settings, create_app
from src.services.jobs import Jobs

URL = "/api/v1/jobs"


def response(data):
    item = MagicMock(status=200)
    item.json = AsyncMock(return_value=data)
    item.__aenter__.return_value = item
    return item


class TestJobs(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(TemporaryDirectory()))
        self.config = Settings(_env_file=None, aai_token="test", taskori_key="local",
                               taskori_data=self.directory)
        self.post = self.enterContext(patch("aiohttp.ClientSession.post", new_callable=AsyncMock))
        self.post.side_effect = [response({"upload_url": "test"}), response({"id": "abc"})]
        self.get = self.enterContext(patch("aiohttp.ClientSession.get"))
        self.get.return_value = response({"status": "completed", "text": "Да",
            "utterances": [{"start": 10, "end": 500, "speaker": "A", "text": "Да"}]})

    def client(self):
        return self.enterContext(TestClient(create_app(self.config), headers={"X-Taskori-Key":"local"}))

    def wait(self, client, url):
        for _ in range(100):
            job = client.get(url).json()
            if job["status"] in ("failed", "completed"):
                return job["status"]
            time.sleep(.02)
        self.fail("worker timeout")

    def test_completed(self):
        c = self.client()
        r = c.post(URL, files={"file": ("sample.wav", b"sample")})
        self.assertEqual(r.status_code, 202)
        url = URL + "/" + r.json()["id"]
        self.assertEqual(self.wait(c, url), "completed")
        self.assertEqual(c.get(url+"/result").json()["segments"][0]["start"], 10)
        self.assertFalse((self.directory / r.json()["id"]).exists())
        self.assertTrue(self.post.await_args.kwargs["json"]["speaker_labels"])

    def test_validation(self):
        c = self.client()
        for name, body, code in [("a.exe", b"x", 415), ("a.mp3", b"", 400)]:
            self.assertEqual(c.post(URL, files={"file": (name, body)}).status_code, code)
        self.assertEqual(c.get(URL+"/"+str(uuid4())).status_code, 404)
        c.headers.clear()
        self.assertEqual(c.get(URL+"/"+str(uuid4())).status_code, 401)
        self.post.assert_not_called()

    def test_failed(self):
        self.get.return_value = response({"status": "error"})
        c = self.client()
        uid = c.post(URL, files={"file": ("sample.mp4", b"sample")}).json()["id"]
        url = URL+"/"+uid
        self.assertEqual(self.wait(c, url), "failed")
        self.assertEqual(c.get(url+"/result").status_code, 409)
        self.assertFalse((self.directory/uid).exists())

    def test_restart(self):
        db = Jobs(self.directory, "test").db
        uid = str(uuid4())
        db.execute("INSERT INTO jobs(id,status,remote) VALUES (?, 'processing','abc')", (uid,))
        db.close()
        self.assertEqual(self.wait(self.client(), URL+"/"+uid), "completed")
        self.post.assert_not_called()
