# Furbo Treat Launcher

Toss treats from a Furbo camera with Home Assistant: a button, an action for
your own automations, and a built-in daily treat schedule with fixed or random
timing, a minimum gap between treats, and chances for bonus double and triple
launches.

> Unofficial. Furbo has no public API; this uses the same private protocol as
> the Furbo app, so a Furbo app or firmware update could break it.

## How it works

```
Home Assistant  ──HTTP──▶  Furbo Treat Bridge add-on  ──P2P──▶  Furbo camera
 (integration)              (Furbo sign-in, treat API)
```

Furbo's cloud "toss treat" call answers success without tossing anything, so a
toss has to go over the camera's encrypted peer-to-peer link. That link needs a
closed-source library that cannot load inside Home Assistant itself, so it runs
in a small add-on next to it.

## Requirements

- Home Assistant OS or Supervised (for the add-on), 2025.4 or newer
- A 64-bit machine (amd64 or aarch64; a 32-bit Raspberry Pi OS will not work)
- [HACS](https://hacs.xyz)
- Your Furbo account email and password

Built for the **Furbo 360° Dog Camera** (FB0030), the model where tossing over
this protocol has been verified. Other 360° and Mini 360° models use the same
commands but are untested.

## Install

### 1. The bridge add-on

1. **Settings → Add-ons → Add-on Store → ⋮ → Repositories**, add
   `https://github.com/archieprichard/FurboTreatLauncher`
2. Install **Furbo Treat Bridge** (Home Assistant builds it on your machine;
   give it a few minutes).
3. In its **Configuration**, enter your Furbo **email** and **password**. Leave
   **api_token** blank to have one generated, or set any long random string.
4. **Start** it and open the **Log**. You'll see
   `Furbo emailed a verification code`, and the generated API token if you left
   it blank.

### 2. The integration

1. **HACS → ⋮ → Custom repositories**, add
   `https://github.com/archieprichard/FurboTreatLauncher` as an **Integration**.
2. Install **Furbo Treat Launcher** and restart Home Assistant.
3. **Settings → Devices & services → Add integration → Furbo Treat Launcher**.
   Keep host `127.0.0.1` and port `8792`, paste the API token, then enter the
   code Furbo emailed you.

You enter a code once. The bridge keeps the proof Furbo hands back and signs
itself in again when Furbo's daily session expires. If Furbo ever does ask for
a new code, Home Assistant asks you to re-authenticate the integration under
**Settings → Devices & services**, where you enter it.

## What you get

On the camera's device page. **Toss treat**, **Play treat sound** and **Treat schedule** are under
**Controls**; everything you set once (counts, window, mode, gaps, bonus launches, photos) is under
**Configuration**:

| Entity | What it does |
| --- | --- |
| **Toss treat** | Tosses one treat now |
| **Play treat sound** | Plays the toss sound without a treat |
| **Treats today** | Every treat the bridge tossed today, from any source |
| **Treat schedule** | Turns the daily schedule on or off |
| **Treats per day** | How many scheduled treats a day |
| **Schedule window start / end** | The daily window, e.g. 08:00–18:00 |
| **Schedule mode** | *Fixed*: evenly spread. *Random*: new times every day |
| **Minimum time between treats** | Honored strictly; if the count doesn't fit, it gives as many as fit |
| **Double launch** / **Double launch chance** | After a scheduled treat, a chance of a second one |
| **Triple launch** / **Triple launch chance** | After a double launch, a chance of a third one |
| **Bonus launch delay** | Seconds from a treat to its double, and from a double to its triple (default 30) |
| **Next scheduled treat** | When the next one goes; attributes list today's plan and any problem |
| **Treat photos** | Main switch for photos with every toss (on by default) |
| **Photo at +1 s** / **+2 s** / **+3 s** | Which moments after the toss to photograph (+1 s and +2 s on by default) |
| **Treat photo +1 s** / **+2 s** / **+3 s** | The photos from the most recent toss |
| **Keep treat photos for** | Days of photos to keep (default 14); older days are deleted at midnight |

### Treat photos

Every toss (scheduled, double, triple, button or action) takes a photo at
each moment you've switched on: 1, 2 and/or 3 seconds after the treat leaves. They're saved under **Media → My media →
furbo_treats**, in a folder per camera and per day, named like
`18-40-12_+1s.jpg`. At two photos a toss and about 26 tosses a night, expect roughly 10–20 MB a day; a third photo adds half again.

To take them, the bridge starts the camera's video just before the toss and
stops it after the last photo you've switched on, so a toss with photos takes a few seconds longer (about one more with +3 s on). If a
photo can't be taken (for example, the camera is switched off in the Furbo
app), the treat is still tossed and the add-on log says why.

The treat event includes the photo URLs, so a notification can show one:

```yaml
triggers:
  - trigger: event
    event_type: furbo_treats_scheduled_treat
    event_data:
      success: true
conditions:
  - "{{ trigger.event.data.photos | count > 0 }}"
actions:
  - action: notify.mobile_app_your_phone
    data:
      message: "Treat time!"
      data:
        image: "{{ trigger.event.data.photos[-1] }}"
```

### How the schedule behaves

- **Fixed** with 3 treats from 08:00 to 18:00 gives 08:00, 13:00 and 18:00.
- **Random** picks fresh times each day, at least the minimum gap apart.
- Changing a setting mid-day re-plans only what's left, counting treats
  already given.
- A restart keeps the day's plan; a random day isn't re-rolled.
- A treat that was due while Home Assistant was down is **skipped**, never
  made up later.
- A failed treat (camera briefly offline) is retried once, 2 minutes later.
- Double and triple launches are bonuses: they don't use up treats per day,
  but they do count toward the bridge's daily limit.
- Overnight windows (e.g. 22:00–06:00) aren't supported.

### Action

```yaml
action: furbo_treats.toss_treat
data:
  device_id: <your Furbo device>
  count: 2   # 1–5, two seconds apart
```

### Event

Every scheduled, double and triple launch fires `furbo_treats_scheduled_treat`
with `success`, and `error` when it failed. To get a phone notification when a
scheduled treat fails:

```yaml
triggers:
  - trigger: event
    event_type: furbo_treats_scheduled_treat
    event_data:
      success: false
actions:
  - action: notify.notify
    data:
      message: "Furbo treat failed: {{ trigger.event.data.error }}"
```

## Safety limits

Set in the add-on's configuration; they apply to every treat, however it was
triggered:

- **daily_limit** (default 20): the most treats per day. `0` turns it off.
- **min_interval** (default 5 s): the shortest time between treat requests.
  Keep it at or below the bonus launch delay if you use double or triple launches.

## Security

- The bridge's treat API listens on **127.0.0.1** only, so nothing else on your network can reach it.
  Turn on `listen_on_network` in the add-on only if you need to; it then accepts the API token over plain HTTP.
- Every request needs the API token. A generated one is printed in the add-on log only the first time
  (turn on `show_api_token` and restart to see it again).
- Your Furbo password stays in the add-on; the log never shows it and masks your email address.
- Treat photos are stored in Home Assistant's media folder, viewable by any Home Assistant user.
- The camera link uses ThroughTek's closed-source TUTK library, downloaded when the add-on is built and
  checked against a fixed SHA-256.

## Credits

The Furbo sign-in flow and the camera protocol details come from
[ha-furbo](https://github.com/willbeeching/ha-furbo), which reverse engineered
them and verified a treat toss on real hardware. This project is a
treat-focused rebuild; ha-furbo also does live video and camera settings.
