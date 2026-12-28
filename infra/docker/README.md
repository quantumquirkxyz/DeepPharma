# Local Docker Compose runtime

This stack starts a disposable PostgreSQL database plus `apps/api`,
`apps/agents`, and `apps/web` using the same
[`docker-compose.yml`](docker-compose.yml) consumed by CI.

## Verified local runtime

Kiri is installed on the reference Ubuntu machine as `kiri 0.3.2`. There is no
named `kiri` Docker context in `docker context ls`; the active `default`
context points to `unix:///run/kiri/docker.sock`, and `DOCKER_HOST` currently
overrides the selected context. Therefore the verified command is standard
Compose against the active Kiri-backed Docker socket:

```bash
docker compose -f infra/docker/docker-compose.yml up --build -d --wait --wait-timeout 180
```

If a developer deliberately creates a named context, the equivalent form is:

```bash
docker --context kiri compose -f infra/docker/docker-compose.yml up --build -d --wait
```

Alternatively, a Kiri installation that provides the Compose wrapper may use:

```bash
kiri compose -f infra/docker/docker-compose.yml up --build -d --wait
```

The named-context and wrapper commands are not assumed to exist on this
machine; verify them with `docker context ls` and `kiri --help` first.

Probe all three services and the checked generated contracts:

```bash
python3 infra/docker/contract_test.py
```

Run the existing Playwright suite against the already-running Compose web
container:

```bash
  (cd apps/web && PLAYWRIGHT_USE_COMPOSE=1 WEB_TEST_PORT=3000 bun run e2e)
```

Stop and remove the disposable database volume:

```bash
docker compose -f infra/docker/docker-compose.yml down -v
```

## CI boundary

`.github/workflows/e2e.yml` uses standard Docker on the GitHub-hosted runner.
It does not require Kiri. The workflow builds and waits for this same Compose
file, runs `contract_test.py`, and runs Playwright against the published web
port before removing the stack and its disposable volume.
