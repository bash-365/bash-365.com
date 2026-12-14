# bash-365/.github

BASH Consulting LLC's control plane: a fleet instance of [bamr87/bamr87](https://github.com/bamr87/bamr87) ([ADR 0011](https://github.com/bamr87/bamr87/blob/main/docs/adr/0011-one-framework-many-instances.md)), run for `bash-365` alone.

| File | What it is |
| --- | --- |
| `_data/projects.yml` | The registry: every repository this fleet lists. |
| `_data/fleet.yml` | The settings overlay. `hub.owners` is what "owned" means here, `framework:` is the framework version this instance is built for, and everything else is the framework's default. |
| `_data/profile.yml` | The identity the console shows: name, links and avatar. |
| `profile/README.md` | The organization's GitHub profile. Its project list is generated from the registry. |
| `.github/workflows/instance-check.yml` | Weekly and on every pull request: how this instance has drifted from the framework. |

## Running the console

```bash
git clone https://github.com/bamr87/bamr87 framework
git clone https://github.com/bash-365/.github instance
FLEET_HOME="$PWD/instance" framework/tools/dash console
```

## Staying aligned with the framework

```bash
FLEET_HOME="$PWD/instance" framework/tools/dash instance check   # what has drifted
framework/tools/dash upgrade --instance instance                  # dry run: what the kit would change
framework/tools/dash upgrade --instance instance --write          # apply, then review and commit
```

`upgrade` replaces only the files the kit manages and you have not edited, regenerates the project list in `profile/README.md`, and records the kit version in `_data/fleet.yml` `framework.kit`. Moving `framework.ref` to a new major is your decision: `--ref vN`.
