"""Exercise the existing internal deployment script with fake system commands."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FAKE = """#!/bin/bash
name="$(basename "$0")"
echo "$name $PWD $*" >> "$LOG"
case "$name" in
getent)
    if [[ "$2" == xo-code-busters-admin ]]; then
        if [[ "$MISSING_ADMIN" == 1 && ! -f "$LOG.$1" ]]; then exit 2; fi
        if [[ "$1" == passwd ]]; then
            echo 'xo-code-busters-admin:x:102:202::/nonexistent:/usr/sbin/nologin'
        else
            echo 'xo-code-busters-admin:x:202:'
        fi
    else exit 2; fi;;
id)
    if [[ "$2" == xo-code-busters-admin ]]; then
        case "$1" in
        -u) if [[ "$SHARED_UID" == 1 ]]; then echo 101; else echo 102; fi;;
        -g) echo 202;;
        -gn|-Gn) echo xo-code-busters-admin;;
        *) exit 2;;
        esac
    elif [[ "$2" == xo-code-busters ]]; then
        case "$1" in
        -u) echo 101;;
        -g) echo 201;;
        -gn|-Gn) echo xo-code-busters;;
        *) exit 2;;
        esac
    elif [[ "$1" == -u && -z "$2" ]]; then echo 101;
    else exit 2; fi;;
git)
    case "$3" in
    rev-parse)
        case "$4" in
        --show-toplevel) echo "$DEPLOY_ROOT";;
        FETCH_HEAD) echo "$FETCHED_SHA";;
        HEAD) echo "${CHECKOUT_SHA:-$FETCHED_SHA}";;
        *) exit 2;;
        esac;;
    branch) echo main;;
    remote) echo https://github.com/Sarajevo001/xo-code-busters;;
    fetch) if [[ "$FAIL_FETCH" == 1 ]]; then exit 1; fi;;
    reset) ;;
    *) exit 2;;
    esac;;
sudo)
    case "$1" in
    /usr/sbin/groupadd) touch "$LOG.group";;
    /usr/sbin/useradd) touch "$LOG.passwd";;
    test) if [[ "$2" == -x && "$3" == "$MISSING_TOOL" ]]; then exit 1; fi;;
    -u) if [[ "$FAIL_ACCESS" == "$2" ]]; then exit 1; fi;;
    systemctl) if [[ "$2" == restart && "$3" == xo-code-busters.service && "$FAIL_USER" == 1 ]]; then exit 1; fi;;
    esac;;
systemctl)
    if [[ "$1" == show ]]; then
        case "$4" in
        xo-code-busters.service) echo 1001;;
        xo-code-busters-admin.service) echo 1002;;
        *) exit 2;;
        esac
    fi;;
ps)
    case "$2:$4" in
    euid=:1001) echo 101;;
    egid=:1001) if [[ "$FAIL_GID" == 1 ]]; then echo 999; else echo 201; fi;;
    euid=:1002) echo 102;;
    egid=:1002) echo 202;;
    *) exit 2;;
    esac;;
curl) echo '{"status":"ok"}';;
esac
exit 0
"""


class ServiceDeploymentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.log = self.path / "log"
        for name in ("sudo", "systemctl", "npm", "curl", "sleep", "getent", "id", "ps"):
            f = self.path / name
            f.write_text(FAKE)
            f.chmod(0o755)
        self.env = dict(os.environ, PATH=str(self.path)+":"+os.environ["PATH"],
                        LOG=str(self.log), XO_DEPLOY_SELF_UPDATED="1", XO_DEPLOY_LOCK_HELD="1")
        self.cmd = ["bash", str(ROOT / "deploy/deploy-xo.sh")]

    def execute(self, **options):
        self.log.unlink(missing_ok=True)
        result = subprocess.run(self.cmd, env=dict(self.env, **options),
                                capture_output=True, text=True)
        return result, self.log.read_text()

    def test_order_and_failure(self):
        result, lines = self.execute()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLess(lines.index("restart xo-code-busters.service"),
                        lines.index("restart xo-code-busters-admin.service"))
        self.assertIn("/src/user/server ci --omit=dev", lines)
        self.assertIn("/src/admin/server ci --omit=dev", lines)
        self.assertIn("sudo " + str(ROOT) + " -u xo-code-busters-admin test -r", lines)
        self.assertIn("GID=202", result.stdout)
        result, lines = self.execute(FAIL_USER="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("restart xo-code-busters-admin.service", lines)

    def test_missing_admin_provisioned_once(self):
        result, lines = self.execute(MISSING_ADMIN="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("groupadd --system xo-code-busters-admin", lines)
        self.assertIn("useradd --system --gid xo-code-busters-admin --no-create-home", lines)
        result, lines = self.execute(MISSING_ADMIN="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("groupadd --system", lines)
        self.assertNotIn("useradd --system", lines)

    def test_missing_privileged_command_stops_before_creation(self):
        result, lines = self.execute(MISSING_ADMIN="1", MISSING_TOOL="/usr/sbin/useradd")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("/usr/sbin/useradd is unavailable", result.stderr)
        self.assertNotIn("groupadd --system", lines)
        self.assertNotIn("useradd --system", lines)
        self.assertNotIn("systemctl", lines)

    def test_public_entry_without_administrative_path(self):
        if os.geteuid() == 0:
            self.skipTest("deployment deliberately rejects root")
        root = self.path / "checkout"
        (root / "deploy").mkdir(parents=True)
        for name in ("deploy.sh", "deploy-xo.sh", "projects.json"):
            shutil.copyfile(ROOT / "deploy" / name, root / "deploy" / name)
        for name in ("deploy_projects.py", "apply_caddy.py"):
            (root / "deploy" / name).touch()
        for directory in ("src/user/server", "src/admin/server"):
            (root / directory).mkdir(parents=True)
        for name in ("bash", "dirname", "basename", "cut", "grep", "tr", "touch"):
            (self.path / name).symlink_to(shutil.which(name))
        for name in ("git", "flock", "caddy", "python3", "systemd-analyze", "cmp", "mktemp", "install"):
            target = self.path / name
            target.write_text(FAKE)
            target.chmod(0o755)
        env = dict(self.env, PATH=str(self.path), DEPLOY_ROOT=str(root),
                   TMPDIR=str(self.path), MISSING_ADMIN="1", FETCHED_SHA="a" * 40)
        env.pop("XO_DEPLOY_EXPECTED_SHA", None)
        env.pop("XO_DEPLOY_TARGET_SHA", None)
        env.pop("CHECKOUT_SHA", None)
        env.pop("XO_DEPLOY_SELF_UPDATED")
        env.pop("XO_DEPLOY_LOCK_HELD")
        probe = subprocess.run(["/bin/bash", "-c",
                                "if command -v groupadd || command -v useradd; then exit 1; fi"],
                               env=env, capture_output=True, text=True)
        self.assertEqual(probe.returncode, 0, probe.stdout)
        result = subprocess.run(["/bin/bash", str(root / "deploy/deploy.sh")],
                                env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = self.log.read_text()
        self.assertIn("fetch --no-tags origin main", lines)
        self.assertIn("reset --hard " + "a" * 40, lines)
        self.assertIn("XO deployment target: " + "a" * 40, result.stdout)
        self.assertEqual(lines.count("fetch --no-tags origin main"), 1)
        self.assertEqual(lines.count("rev-parse FETCH_HEAD"), 1)
        self.assertIn("/usr/sbin/groupadd --system", lines)
        self.assertIn("/usr/sbin/useradd --system", lines)
        self.assertIn("apply_caddy.py", lines)
        self.assertLess(lines.index("reset --hard " + "a" * 40), lines.index("groupadd --system"))
        self.log.unlink(missing_ok=True)
        result = subprocess.run(["/bin/bash", str(root / "deploy/deploy.sh")],
                                env=dict(env, FAIL_FETCH="1"), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        lines = self.log.read_text()
        self.assertNotIn("reset --hard", lines)
        self.assertNotIn("systemctl", lines)
        self.assertNotIn("apply_caddy.py", lines)

        self.log.unlink(missing_ok=True)
        result = subprocess.run(["/bin/bash", str(root / "deploy/deploy.sh")],
                                env=dict(env, CHECKOUT_SHA="b" * 40), capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("checkout differs from fetched deployment SHA", result.stderr)
        lines = self.log.read_text()
        self.assertIn("reset --hard " + "a" * 40, lines)
        self.assertNotIn("systemctl", lines)
        self.assertNotIn("apply_caddy.py", lines)

        self.log.unlink(missing_ok=True)
        result = subprocess.run(["/bin/bash", str(root / "deploy/deploy.sh")],
                                env=dict(env, XO_DEPLOY_SELF_UPDATED="1", XO_DEPLOY_LOCK_HELD="1"),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("XO deployment target: " + "a" * 40, result.stdout)
        lines = self.log.read_text()
        self.assertNotIn("fetch --no-tags", lines)
        self.assertNotIn("reset --hard", lines)
        self.assertIn("apply_caddy.py", lines)

    def test_shared_uid_rejected(self):
        result, lines = self.execute(SHARED_UID="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("systemctl", lines)

    def test_access_failure_prevents_service_restart(self):
        result, lines = self.execute(FAIL_ACCESS="xo-code-busters")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("restart xo-code-busters.service", lines)
        self.assertNotIn("restart xo-code-busters-admin.service", lines)

    def test_effective_gid_mismatch_rejected(self):
        result, lines = self.execute(FAIL_GID="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Recovery not verified", result.stderr)
        self.assertNotIn("restart xo-code-busters-admin.service", lines)


if __name__ == "__main__":
    unittest.main()
