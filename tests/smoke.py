"""Exercise the built Hypr image and a disposable CouchDB on a private network."""

import json
import secrets
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def docker(*args):
    return subprocess.check_output(["docker", *args], cwd=ROOT, text=True).strip()


class ImageTest(unittest.TestCase):
    def start(self, alias, image, *options):
        container = docker(
            "run",
            "-d",
            "--network",
            self.network,
            "--network-alias",
            alias,
            *self.auth,
            *options,
            image,
        )
        self.addCleanup(docker, "rm", "-fv", container)
        return container

    def request(self, url, *options):
        # Use CouchDB's own curl so neither service needs a published port.
        return docker("exec", self.db, "curl", "-fs", "--max-time", "15", *options, url)

    def test_generators(self):
        tag = "hypr-smoke-" + secrets.token_hex(8)
        docker("build", "-t", tag, ".")
        self.addCleanup(docker, "image", "rm", tag)
        self.network = docker("network", "create", "--internal", tag)
        self.addCleanup(docker, "network", "rm", self.network)

        password = secrets.token_hex(16)
        self.auth = ("-e", "COUCHDB_USER=smoke", "-e", "COUCHDB_PASSWORD=" + password)
        self.db = self.start("db", "couchdb:3.5.3")
        wait = ("--retry", "30", "--retry-delay", "1", "--retry-connrefused")
        self.request("http://localhost:5984/_up", *wait)
        app = self.start("app", tag, "-e", "COUCHDB_URL=http://db:5984")
        self.assertRegex(docker("exec", app, "java", "--version"), r"^openjdk 25[. ]")

        url = "http://app:8080/v1/generators.json"
        self.assertEqual(json.loads(self.request(url, *wait)), [])
        self.request(url, "-X", "POST")
        events = json.loads(self.request(url))
        self.assertCountEqual(
            [event["type"] for event in events],
            ["new", "download", "purchase", "rating"],
        )

        docs = json.loads(
            self.request(
                "http://localhost:5984/generators/_all_docs?include_docs=true",
                "-u",
                "smoke:" + password,
            )
        )
        # Keep the API's id/revision separate from CouchDB's reserved keys.
        expected = []
        for event in events:
            self.assertNotIn("_id", event)
            self.assertNotIn("_rev", event)
            doc = event.copy()
            doc["_id"] = doc.pop("id")
            doc["_rev"] = doc.pop("revision")
            expected.append(doc)
        self.assertCountEqual([row["doc"] for row in docs["rows"]], expected)

        docker("restart", "-t", "2", app)
        self.assertCountEqual(json.loads(self.request(url, *wait)), events)


if __name__ == "__main__":
    unittest.main()
