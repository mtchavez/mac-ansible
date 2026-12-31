# mac-ansible

Personal mac setup provisioned through Ansible

## Installation

```
git clone https://github.com/mtchavez/mac-ansible && cd mac-ansible
./setup
```

`./setup` installs Homebrew and uv if missing, then runs `mac-osx.yml` with the Ansible version pinned in `uv.lock`.
Extra args go to `ansible-playbook`, e.g. `./setup --tags brew`.

## Brew profiles

Packages live in `brew/<profile>.Brewfile`: `core`, `mac`, `mac-admin` (casks that
ask for the admin password), `dev`, `gamedev`, `personal`, `mas` (App Store apps,
needs a signed-in account). `brew_profiles` in `group_vars/all` picks which ones
install; override per machine, e.g. `./setup -e '{"brew_profiles": ["core", "dev"]}'`.
Apps already installed by hand are adopted, not reinstalled.

## Tools and runtimes

`mise` manages language runtimes and developer CLIs.
The versions live in `roles/mise/defaults/main.yml` and are written to `~/.config/mise/config.toml`.
Bun globals, `uv tool` installs, and Zig through `zvm` are managed by the same role.
Homebrew keeps system packages and GUI apps.

## Verify

`uv run ansible-playbook verify.yml` asserts that the expected commands and directories exist, that fish is the login shell, that mise has every tool installed and that every brew profile is satisfied.

## Drift

`make drift` lists what is installed on this machine but missing from the repo: Homebrew formulae and casks, App Store apps, mise tools, bun globals and uv tools.
It only reports and never uninstalls anything.

## CI

GitHub Actions lints (`yamllint`, `ansible-lint`) and provisions a fresh macOS
runner with `./setup`, then runs `verify.yml`. CI overrides live in `ci/vars.yml`
(`core` profile only, plus a small mise toolset on pull requests).
The weekly run installs the full toolset and the vimfiles role.

## Roles

Some roles are tied directly to my personal setup. If you are using this you could
remove these roles from the `mac-osx.yml` playbook or override variables to get
your own personal setup.

### Vimfiles

Currently this role pulls my vimfiles repository and runs an install command. You
could override specific variables here to point to your own vim repo and run a
different install command to get your own setup.

### Dotfiles

Same thing here as with the vimfiles role. It will pull from a repository and run
an install command to setup any dotfiles or profile specific files.
