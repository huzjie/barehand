import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.sandbox.policy import SandboxPolicy, from_config
from barehand.sandbox import denylist, profile
from barehand.sandbox.secrets import scrub_env, redact
from barehand.core.errors import CommandBlocked


class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.policy = SandboxPolicy(workspace=".", allow_write=["."], deny_network=True)

    def test_recursive_delete_blocked(self):
        with self.assertRaises(CommandBlocked):
            self.policy.check_command("rm -rf /")

    def test_network_blocked(self):
        with self.assertRaises(CommandBlocked):
            self.policy.check_command("curl http://example.com")

    def test_localhost_allowed_with_curl_still_blocked(self):
        with self.assertRaises(CommandBlocked):
            self.policy.check_command("curl http://127.0.0.1:8000/health")

    def test_read_only_work_allowed(self):
        self.assertTrue(self.policy.check_command("grep -rn TODO src && wc -l src/*.py"))

    def test_fork_bomb_blocked(self):
        with self.assertRaises(CommandBlocked):
            self.policy.check_command(":(){ :|:& };:")

    def test_custom_pattern(self):
        policy = SandboxPolicy(workspace=".", allow_write=["."], extra_patterns=[r"bash_history"])
        with self.assertRaises(CommandBlocked):
            policy.check_command("cat ~/.bash_history")

    def test_write_containment(self):
        from barehand.core.errors import PathDenied
        with self.assertRaises(PathDenied):
            self.policy.check_write("/etc/passwd")


class TestSecrets(unittest.TestCase):
    def test_env_scrubbed(self):
        env = {"PATH": "/bin", "GITHUB_TOKEN": "x", "MY_API_KEY": "y"}
        out = scrub_env(env, ["GITHUB_TOKEN"])
        self.assertNotIn("GITHUB_TOKEN", out)
        self.assertNotIn("MY_API_KEY", out)
        self.assertIn("PATH", out)

    def test_redact_bearer(self):
        self.assertIn("[redacted]", redact("token ghp_" + "a" * 30))

    def test_redact_assignment(self):
        self.assertIn("[redacted]", redact("DB_PASSWORD=hunter2"))

    def test_profile_names(self):
        self.assertIn("strict", profile.names())


class TestDenylist(unittest.TestCase):
    def test_labels_returned(self):
        self.assertIsNotNone(denylist.match("sudo apt install x"))
        self.assertIsNone(denylist.match("ls -la"))

    def test_network_hit(self):
        self.assertEqual(denylist.network_hit("git clone https://x"), "git clone")
        self.assertIsNone(denylist.network_hit("ls -la"))


if __name__ == "__main__":
    unittest.main()
