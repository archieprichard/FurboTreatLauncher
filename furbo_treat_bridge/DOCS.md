# Furbo Treat Bridge

Signs in to your Furbo account and sends treat commands to your Furbo camera
over its encrypted peer-to-peer link, for the **Furbo Treat Launcher**
integration.

## Setup

1. Enter your Furbo **email** and **password**.
2. Leave **api_token** blank to have one generated. It's printed in the log
   the first time only; to see it again, turn on **show_api_token**, restart,
   then turn it off. Or set your own string of at least 16 random characters.
   The integration needs the same value.
3. Start the add-on. Furbo emails you a verification code; enter it when you
   add the Furbo Treat Launcher integration.

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `email`, `password` | | Your Furbo account. Stored only in this add-on. |
| `api_token` | generated | Shared secret for the integration. |
| `show_api_token` | off | Turn on and restart to print the generated token in the log again. |
| `listen_on_network` | off | Off: only Home Assistant on this machine can reach the treat API. On: any device on your network can, with the token, over plain HTTP. |
| `min_interval` | 5 | Shortest time between treat requests, in seconds. Keep it at or below the integration's bonus launch delay. |
| `daily_limit` | 20 | Most treats per day, from any source. `0` turns the limit off. |
| `reset_session` | off | Turn on, restart, then turn off again: forgets the Furbo sign-in (after a password change or switching accounts). |
| `log_level` | info | `debug` for troubleshooting. |

## Notes

- The add-on uses the host network: the camera link hole-punches over UDP.
  The treat API listens on **127.0.0.1:8792**, reachable only from this
  machine, unless `listen_on_network` is on.
- When Home Assistant builds this add-on, it downloads ThroughTek's TUTK
  library from the docker-wyze-bridge project, pinned to one exact file and
  checked against a SHA-256. That library is closed source and is not part of
  this repository.
- Your Furbo password is used only to sign in to Furbo and never leaves this
  add-on. The stored session lives in the add-on's private data folder,
  readable only by the add-on.
- The log never shows your password, and shows your email address masked
  (`o***@example.com`).
- Treat photos are saved in Home Assistant's media folder, where any Home
  Assistant user can view them under **Media**.
