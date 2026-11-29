#!/usr/bin/env bash
# Internal Express reconciliation; Git synchronization belongs to deploy.sh.
set -Eeuo pipefail
[[ "${XO_DEPLOY_SELF_UPDATED:-}" == 1 && "${XO_DEPLOY_LOCK_HELD:-}" == 1 ]] || {
  echo "Run bash deploy/deploy.sh instead." >&2; exit 1;
}
cd "$(dirname "${BASH_SOURCE[0]}")/.."
deploy_service() (
  set -Eeuo pipefail
  local directory="$1" service="$2" port="$3" page="$4"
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
  local i
  for ((i=1; i<=30; i++)); do
    if curl -fsS --max-time 2 "http://127.0.0.1:$port/api/health" | grep -Eq '"status"[[:space:]]*:[[:space:]]*"ok"' &&
       curl -fsS --max-time 2 "http://127.0.0.1:$port$page" >/dev/null; then
      echo "Local health OK: $service"
      exit 0
    fi
    sleep 1
  done
  false
)
deploy_user() { deploy_service src/server xo-code-busters.service 3000 /client/mock.html; }
deploy_admin() { deploy_service src/admin-server xo-code-busters-admin.service 3001 /; }
deploy_user
deploy_admin
