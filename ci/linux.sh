#!/usr/bin/env bash
#
# Provision a fresh Debian, Ubuntu or Arch image the way a new machine would be.
# Run as root inside the container, with this repository mounted at /src:
#   docker run --rm -v "$PWD:/src:ro" debian:stable bash /src/ci/linux.sh
# archlinux:latest works the same way.
set -euxo pipefail

if [ "$(id -u)" -eq 0 ]; then
  if command -v pacman >/dev/null 2>&1; then
    pacman -Syu --noconfirm --needed sudo
  else
    apt-get update
    apt-get install -y sudo
  fi
  useradd --create-home --shell /bin/bash dev
  echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev
  # Without .git: a worktree's .git file points at a path outside the container.
  mkdir /home/dev/mac-ansible
  tar -C /src --exclude=.git -cf - . | tar -C /home/dev/mac-ansible -xf -
  chown -R dev:dev /home/dev/mac-ansible
  exec sudo -u dev -H env USER=dev CI=true bash /home/dev/mac-ansible/ci/linux.sh
fi

cd "$HOME/mac-ansible"
export PATH="$HOME/.local/bin:$PATH"
vars=(-e @ci/vars-quick.yml)
tags="base,shell,tmux,dotfiles,mise,vimfiles"

./setup "${vars[@]}" --tags "$tags"
uv run --locked --no-dev ansible-playbook verify.yml "${vars[@]}"

# A second run must change nothing.
./setup "${vars[@]}" --tags "$tags" | tee second.log
grep -E 'changed=0 ' second.log
