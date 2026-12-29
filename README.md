# mac-ansible

Personal mac setup provisioned through Ansible

## Installation

```
git clone https://github.com/mtchavez/mac-ansible && cd mac-ansible
./setup
```

`./setup` installs Homebrew and Ansible if missing, then runs `mac-osx.yml`.
Extra args go to `ansible-playbook`, e.g. `./setup --tags brew`.

## Verify

`ansible-playbook verify.yml` asserts the expected commands and directories exist.

## CI

GitHub Actions lints (`yamllint`, `ansible-lint`) and provisions a fresh macOS
runner with `./setup`, then runs `verify.yml`. CI overrides live in `ci/vars.yml`
(public HTTPS repo URLs, trimmed packages) and cover a subset of roles for now.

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
