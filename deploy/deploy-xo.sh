#!/usr/bin/env bash
# Internal Express reconciliation; Git synchronization belongs to deploy.sh.
set -Eeuo pipefail
[[ "${XO_DEPLOY_SELF_UPDATED:-}" == 1 && "${XO_DEPLOY_LOCK_HELD:-}" == 1 ]] || {
  echo "Run bash deploy/deploy.sh instead." >&2; exit 1;
}
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# Provision the dedicated administrator identity without modifying the legacy user.
identity_error() { echo "Invalid service execution identity: $*" >&2; exit 1; }
general_uid="$(id -u xo-code-busters)"
general_gid="$(id -g xo-code-busters)"
[[ "$general_uid" != 0 && "$(id -gn xo-code-busters)" == xo-code-busters ]] ||
  identity_error "legacy general account must have its own non-root identity"
# Debian administrative commands need not be on the deployment user's PATH.
group_missing=false
user_missing=false
if ! getent group xo-code-busters-admin >/dev/null; then
  group_missing=true
  sudo test -x /usr/sbin/groupadd || identity_error "/usr/sbin/groupadd is unavailable to sudo"
fi
if ! getent passwd xo-code-busters-admin >/dev/null; then
  user_missing=true
  sudo test -x /usr/sbin/useradd || identity_error "/usr/sbin/useradd is unavailable to sudo"
fi
if [[ "$group_missing" == true ]]; then
  sudo /usr/sbin/groupadd --system xo-code-busters-admin
fi
if [[ "$user_missing" == true ]]; then
  sudo /usr/sbin/useradd --system --gid xo-code-busters-admin --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin xo-code-busters-admin
fi
admin_uid="$(id -u xo-code-busters-admin)"
admin_gid="$(id -g xo-code-busters-admin)"
[[ "$admin_uid" != 0 && "$admin_uid" != "$general_uid" && "$admin_gid" != "$general_gid" ]] ||
  identity_error "general and admin UID/GID must be distinct and non-root"
[[ "$(id -gn xo-code-busters-admin)" == xo-code-busters-admin &&
   "$(id -Gn xo-code-busters-admin)" == xo-code-busters-admin &&
   " $(id -Gn xo-code-busters) " != *" xo-code-busters-admin "* ]] ||
  identity_error "unexpected shared or supplementary group"
admin_entry="$(getent passwd xo-code-busters-admin)"
[[ "$(cut -d: -f6 <<< "$admin_entry")" == /nonexistent &&
   "$(cut -d: -f7 <<< "$admin_entry")" == /usr/sbin/nologin ]] ||
  identity_error "administrator account must have no home and no login shell"
deploy_service() (
  set -Eeuo pipefail
  local directory="$1" service="$2" port="$3" page="$4" account="$5"
  local source="deploy/systemd/$service" unit="/etc/systemd/system/$service"
  local backup="" changed=false active=false enabled=false
  systemctl is-active --quiet "$service" && active=true
  systemctl is-enabled --quiet "$service" && enabled=true
  recover() {
    local rc=$?
    trap - ERR INT TERM
    set +e
    sudo systemctl stop "$service"
    if [[ "$enabled" == false ]]; then sudo systemctl disable "$service"; fi
    if [[ "$changed" == true ]]; then
      if [[ -n "$backup" ]]; then sudo cp "$backup" "$unit"; else sudo rm -f "$unit"; fi
      sudo systemctl daemon-reload
    fi
    if [[ "$active" == true ]]; then sudo systemctl restart "$service"; fi
    echo "Recovery not verified for $service; checkout was already synchronized." >&2
    exit "$rc"
  }
  sudo systemd-analyze verify "$source"
  (cd "$directory" && npm ci --omit=dev)
  # Verify access as the actual runtime identity before touching the unit.
  sudo -u "$account" test -r "$PWD/$directory/server.js"
  sudo -u "$account" test -x "$PWD/$directory"
  sudo -u "$account" test -r "$PWD/$directory/node_modules/express/package.json"
  trap recover ERR
  trap 'false' INT TERM
  if ! sudo cmp -s "$source" "$unit"; then
    if sudo test -f "$unit"; then
      backup="$(sudo mktemp "/etc/systemd/system/$service.backup.XXXXXXXX")"
      sudo cp "$unit" "$backup"
    fi
    changed=true
    sudo install -m 0644 "$source" "$unit"
    sudo systemctl daemon-reload
  fi
  sudo systemctl enable "$service"
  sudo systemctl restart "$service"
  local i pid
  for ((i=1; i<=30; i++)); do
    if curl -fsS --max-time 2 "http://127.0.0.1:$port/api/health" | grep -Eq '"status"[[:space:]]*:[[:space:]]*"ok"' &&
       curl -fsS --max-time 2 "http://127.0.0.1:$port$page" >/dev/null; then
      pid="$(systemctl show --property=MainPID --value "$service")"
      [[ "$pid" =~ ^[1-9][0-9]*$ ]]
      [[ "$(ps -o euid= -p "$pid" | tr -d " ")" == "$(id -u "$account")" ]]
      [[ "$(ps -o egid= -p "$pid" | tr -d " ")" == "$(id -g "$account")" ]]
      echo "Local health and process UID/GID OK: $service (PID=$pid UID=$(id -u "$account") GID=$(id -g "$account"))"
      exit 0
    fi
    sleep 1
  done
  false
)
deploy_user() { deploy_service src/user/server xo-code-busters.service 3000 /client/mock.html xo-code-busters; }
deploy_admin() { deploy_service src/admin/server xo-code-busters-admin.service 3001 / xo-code-busters-admin; }
deploy_user
deploy_admin
