---
title: "Podman instead of Docker on a locked-down Linux machine"
sub-title: "When the operating system is read-only and nobody hands out root, the container tool that already ships with it is usually the right one"
description: "Run Docker-style containers on a Linux machine without root or a background service, using Podman, a docker alias and Docker Compose, in about 15 minutes"
author: "Amr Abdel-Motaleb"
layout: article
date: 2026-11-28T12:00:00.000Z
lastmod: 2026-11-28T12:00:00.000Z
draft: false
categories: [tech]
tags: [containers, podman, docker, linux, devops, sysadmin]
keywords: [podman instead of docker, rootless containers, podman docker alias, podman docker compose, docker without root, immutable linux containers, steamos podman, denver it consultant]
preview: /images/previews/podman-instead-of-docker-on-a-locked-down-linux-ma.png
excerpt: "The machine is read-only, root needs a password nobody wants to hand out, and the next update wipes anything installed outside your home folder. You still need containers."
---

The machine is read-only, root needs a password nobody wants to hand out, and the next operating system update wipes anything installed outside your home folder. You still need to run containers on it.

That describes a growing share of Linux machines: image-based desktops like SteamOS, Fedora Silverblue and Bazzite, and any managed laptop where users don't get administrator rights. We set up exactly this on a SteamOS workstation this week. The answer wasn't to fight the operating system to install Docker. It was to use Podman, which was already there.

## Why the usual Docker install is the wrong fight

The standard Docker install runs a background service (a daemon) as root and writes to system folders. On an image-based operating system that creates three problems:

- **It needs root.** Every install, upgrade and permission fix becomes a ticket to whoever holds the admin password.
- **It doesn't survive updates.** On SteamOS, the system partition is replaced wholesale on update, so a Docker installed there disappears on the next one.
- **It widens the blast radius.** A root daemon means anyone who can reach the Docker socket effectively has root on the machine.

Docker does offer a rootless mode that installs into your home folder. It works, but it's a second piece of software to download, run as a service and keep patched by hand.

## What we'd actually do: Podman with a docker alias

Podman is an open-source container engine that runs the same images and reads the same Dockerfiles as Docker. Two design choices make it the better fit here:

- **No daemon.** Each `podman` command runs as your user and exits. There's no root service to keep alive or secure.
- **Rootless by default.** Containers run inside your own user account, so a misbehaving container can't touch the rest of the system.

Many image-based distributions ship Podman in the base image, so it updates with the operating system instead of falling off. SteamOS 3.9 includes Podman 6 and Distrobox, a tool that builds full Ubuntu, Fedora or Arch environments on top of Podman.

## How it plays out

The whole setup takes about 15 minutes and never asks for an administrator password.

### 1. Confirm Podman works without root

```bash
podman --version
podman unshare cat /proc/self/uid_map
```

The second command should print two lines, the second mapping a range of about 65,000 IDs. That range is what lets containers have their own users without root. If it prints only one line, your administrator needs to add your account to `/etc/subuid` and `/etc/subgid` once.

### 2. Make `docker` mean `podman`

Add this to `~/.bashrc`:

```bash
alias docker=podman
export DOCKER_HOST="unix://${XDG_RUNTIME_DIR}/podman/podman.sock"
```

The alias covers people typing commands. The `DOCKER_HOST` line covers tools that skip the command line and talk to a Docker socket directly, such as editor container extensions and test frameworks. Turn that socket on for your user:

```bash
systemctl --user enable --now podman.socket
systemctl --user enable podman-restart.service
```

The second service restarts containers marked `--restart=always` after a reboot, which Docker does by default and Podman doesn't.

### 3. Let short image names resolve to Docker Hub

Docker assumes `nginx` means Docker Hub. Podman refuses to guess unless you tell it where to look. Create `~/.config/containers/registries.conf`:

```toml
unqualified-search-registries = ["docker.io"]
short-name-mode = "permissive"
```

### 4. Add Docker Compose

`podman compose` hands the work to a Compose program, and the official Docker Compose binary works against the Podman socket. Download it from the [Docker Compose releases page](https://github.com/docker/compose/releases), check it against the published `.sha256` file, place it in `~/.local/bin/docker-compose`, and make it executable with `chmod +x ~/.local/bin/docker-compose`. Your existing `compose.yaml` files then run unchanged with `docker compose up -d`.

### 5. Test it

```bash
docker run --rm hello-world
docker compose version
```

Everything lives in your home folder, so the next operating system update leaves it in place.

## Watch-outs

- **No ports below 1024.** Rootless containers can't bind to port 80 or 443 on the host. Map to `8080:80` instead, or have an administrator lower `net.ipv4.ip_unprivileged_port_start` once.
- **Containers stop at logout.** User services end when the user logs out. For a machine that hosts services, an administrator runs `loginctl enable-linger <user>` once.
- **Compose doesn't update itself.** Replacing `~/.local/bin/docker-compose` with a newer release is a manual step. Put it on the same calendar as your other patching.

## When Docker is still the right call

A few tools need the real Docker engine: Docker Swarm, some continuous integration runners, and Docker Desktop's graphical features. Check those first. Also note that Docker Desktop requires a paid subscription for companies above 250 employees or $10 million in annual revenue ([Docker pricing](https://www.docker.com/pricing/), as of November 2026). Podman is free at any size, which matters once a growing team standardizes on one tool.

## Next step

Containers are the easy part. Deciding which workloads belong on developer machines, which on a shared server and which in the cloud is where small teams lose the most time. If your team is standardizing how it builds and runs software, our [development and DevOps work](/services/dev/) covers exactly that. Book a free consultation through [our contact page](/contact/).
