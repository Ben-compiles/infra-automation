#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_FILE="$ROOT/logs/provisioning.log"

log() {
    printf '%s - %s - Bash: %s\n' \
        "$(date '+%Y-%m-%d %H:%M:%S')" "$1" "$2"
}

main() {
    case "${1:---dry-run}" in
        --dry-run)
            log INFO "Dry run: would install, validate, and start Nginx."
            return 0
            ;;
        --install)
            ;;
        *)
            log ERROR "Usage: setup_nginx.sh [--dry-run|--install]"
            return 2
            ;;
    esac

    if ! command -v pacman >/dev/null || ! command -v systemctl >/dev/null; then
        log ERROR "Install mode requires Arch Linux with systemd."
        return 1
    fi

    if ! sudo -v; then
        log ERROR "Could not authenticate with sudo."
        return 1
    fi

    if pacman -Q nginx >/dev/null 2>&1; then
        log INFO "Nginx is already installed."
    else
        log INFO "Installing Nginx."
        sudo pacman -S --needed nginx
    fi

    log INFO "Checking Nginx configuration."
    sudo nginx -t

    log INFO "Starting Nginx."
    sudo systemctl start nginx
    systemctl is-active --quiet nginx
    log INFO "Nginx is active."
}

mkdir -p "$ROOT/logs"
main "$@" 2>&1 | tee -a "$LOG_FILE"
