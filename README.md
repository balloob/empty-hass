# empty-hass

Run Home Assistant with a pre-onboarded empty configuration.

## Usage

```bash
uvx --from git+https://github.com/balloob/empty-hass empty-hass
```

This will:
1. Create a temporary configuration directory
2. Initialize it with Home Assistant's default configuration
3. Apply a pre-onboarded configuration overlay (skips the onboarding wizard)
4. Start Home Assistant

Stop it with Ctrl+C or `kill`. This removes the temporary configuration directory.

Use `--port` to run on another port than 8123:

```bash
uvx --from git+https://github.com/balloob/empty-hass empty-hass --port 8124
```

Home Assistant requires Python 3.14. uv downloads it if needed.

**Login:** username `test`, password `test`

**Long lived access token:**

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiIyZWZkZGJjZmY0MzQ0NGRlYmUyMDhkNDUyM2RlNTIwMSIsImlhdCI6MTc2OTI4MjkyNiwiZXhwIjoyMDg0NjQyOTI2fQ.ZYSmLdcv5EfGCXrwO2Nd6bxHrxxU-7ieuE0ySwurU9A
```

Print it directly from the CLI:

```bash
uvx --from git+https://github.com/balloob/empty-hass empty-hass --print-access-token
```

## Frontend development

Point Home Assistant at a local frontend checkout by setting
`frontend.development_repo` in the generated `configuration.yaml`:

```bash
uvx --from git+https://github.com/balloob/empty-hass empty-hass \
  --frontend-dev-repo /path/to/frontend
```
