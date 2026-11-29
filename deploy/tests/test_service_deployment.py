"""Exercise the existing internal deployment script with fake system commands."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class ServiceDeploymentTests(unittest.TestCase):
    def test_order_and_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            log = p / "log"
            for name in ("sudo", "systemctl", "npm", "curl", "sleep"):
                f = p / name
                f.write_text("""#!/bin/bash
echo "$(basename "$0") $PWD $*" >> "$LOG"
case "$(basename "$0")" in
sudo) if [[ "$1" == cmp ]]; then exit 0; fi; if [[ "$1" == systemctl && "$2" == restart && "$3" == xo-code-busters.service && "${FAIL_USER:-}" == 1 ]]; then exit 1; fi;;
curl) echo '{"status":"ok"}';;
esac
exit 0
""")
                f.chmod(0o755)
            env = dict(os.environ, PATH=str(p)+":"+os.environ["PATH"], LOG=str(log), XO_DEPLOY_SELF_UPDATED="1", XO_DEPLOY_LOCK_HELD="1")
            cmd = ["bash", str(ROOT / "deploy/deploy-xo.sh")]
            subprocess.run(cmd, env=env, check=True)
            lines = log.read_text()
            self.assertLess(lines.index("restart xo-code-busters.service"), lines.index("restart xo-code-busters-admin.service"))
            self.assertIn("/src/server ci --omit=dev", lines)
            self.assertIn("/src/admin-server ci --omit=dev", lines)
            log.unlink()
            result = subprocess.run(cmd, env=dict(env, FAIL_USER="1"))
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("xo-code-busters-admin.service", log.read_text())

if __name__ == "__main__":
    unittest.main()
