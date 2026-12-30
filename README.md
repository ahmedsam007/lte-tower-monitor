# Tower Monitor

A live dashboard for a **D-Link DWR-921** 4G/LTE router (with its built-in BroadMobi BM806C modem), plus a page for seeing and controlling the devices on your home network.

It runs on your own computer (Windows or macOS), talks to your routers over your home network, and shows everything in your web browser. Nothing is sent to the internet. Because it only uses your home network, it keeps working while the internet is down. That's when you need it most.

## What it shows

**Tower page** (http://127.0.0.1:8765)

- Which cell tower the modem is connected to, and every other tower it can hear, with signal strength (RSRP, RSRQ, SINR)
- Charts of signal, tower switches, ping loss, and download/upload speed, for the last 15 minutes up to 24 hours
- A list of events: tower switches, internet going down or coming back, band changes
- **Tower lock** (optional): keeps the modem on one tower you choose, so it stops jumping to a worse one. If the locked tower doesn't work, the lock is removed again automatically. See [Tower lock](#tower-lock) before you use it.
- Distance to the tower, if you enter your location (or look the tower up on OpenCelliD with your own free key)

**Devices page** (http://127.0.0.1:8765/devices) needs a TP-Link router behind the D-Link:

- Every device on the network, how busy it is now, and how much it used today
- **Limit** a device's speed, or **Block** it from the internet, with one button. Undo works the same way.

**Share public Wi-Fi** (http://127.0.0.1:8765/hotspot): log in once to a public Wi-Fi (the kind with a card and a username/password) on this computer, and let your phone or other devices use it through the computer.

- Shows whether the Wi-Fi has internet or is waiting for you to sign in, and opens the sign-in page
- **Windows**: turns Mobile Hotspot on and off with one button and shows its network name and password. Windows shares the Wi-Fi over the same Wi-Fi card (most cards can; if yours can't, the page says so).
- **Mac**: a Mac can't send Wi-Fi back out over its own Wi-Fi card. The page explains how to share it to a device on a cable instead, and opens the right settings.
- Works without the D-Link: it's also linked from the setup page.

**Activity log** (http://127.0.0.1:8765/log): what Tower Monitor did and what went wrong (start-ups, setup and router errors, lock steps, device changes, Wi-Fi sharing), kept for 14 days. If something doesn't work, press **Copy report** and paste it into a message to whoever helps you. Passwords are never recorded.

## What you need

| | |
|---|---|
| Computer | macOS 11 or newer, or Windows 10/11, on the same network as the router |
| Python | Only without the Mac or Windows app: 3.8 or newer from [python.org](https://www.python.org/downloads/) |
| Router | D-Link DWR-921 (SSH is switched on for you during setup) |
| Devices page (optional) | TP-Link TL-WR841HP with firmware 3.15.2 or WR841HP v3 with 3.16.9 Build 160612 Rel.63618n. An Archer C20 access point is supported optionally for its Wi-Fi list. |

> Tested with one DWR-921 (firmware 4.0.2) and a BM806C modem. Other firmware or modems may answer differently. If a reading stays empty, please open an issue and include what the page shows.

## Install and start

### Mac: the app (easiest)

Nothing else to install: the app has everything inside.

1. **Download** the newest `.dmg` from [Releases](../../releases/latest):
   - `Tower-Monitor-mac-apple-silicon.dmg` for Macs with an M1, M2, M3, M4 or newer chip
   - `Tower-Monitor-mac-intel.dmg` for older Intel Macs

   Not sure? Apple menu → **About This Mac**: "Chip: Apple M…" means Apple Silicon, "Processor: Intel" means Intel.
2. **Open the .dmg** and drag **Tower Monitor** onto **Applications**.
3. **Open Tower Monitor** from Applications. The first time, macOS says it can't check the app (it isn't from the App Store). Press **Done**, then open **System Settings → Privacy & Security**, scroll down, and press **Open Anyway** next to Tower Monitor. You only do this once.
4. If macOS asks to let Tower Monitor **find devices on your local network**, press **Allow**. It needs this to reach the router.
5. **Type the router's password** on the setup page. Tower Monitor finds the router by itself, switches the router's SSH on if it's off, and opens the dashboard.

Its settings and logs are kept in `~/Library/Application Support/Tower Monitor`. To change the router password later, use **Router settings** at the top of the dashboard.

### Windows: the app (easiest)

Nothing else to install: the app has everything inside.

1. **Download** `Tower-Monitor-windows-setup.exe` from [Releases](../../releases/latest).
2. **Open it.** Windows may show "Windows protected your PC" (the app isn't signed with a paid certificate). Press **More info**, then **Run anyway**. You only do this once.
3. Press **Install**. It installs for your Windows account only, so it doesn't ask for an administrator password, and adds Tower Monitor to the Start menu.
4. **Type the router's password** on the setup page. Tower Monitor finds the router by itself, switches the router's SSH on if it's off, and opens the dashboard.

Its settings and logs are kept in `%APPDATA%\Tower Monitor` (they stay there if you uninstall, so a reinstall keeps your settings). To uninstall: **Settings → Apps → Installed apps → Tower Monitor**.

The app uses Windows' built-in Edge WebView2 for its window. If that is missing, the dashboard opens in your web browser instead.

### Windows or Mac without the app (from source)

1. **Download** this project: the green **Code** button, then **Download ZIP**. Unzip it somewhere you'll keep it, such as Documents.
2. **Install Python** if you don't have it, from [python.org](https://www.python.org/downloads/).
   *Windows:* tick **"Add python.exe to PATH"** on the first screen of the installer.
3. **Start it** by double-clicking:
   - Windows: `start-windows.bat`
   - macOS: `start-mac.command`. If macOS says it can't be opened, right-click it, choose **Open**, then **Open** again. Or, in Terminal: `sh start-mac.command`.

   The first start installs a few small Python packages (this needs internet, one time only).
4. **Type the router's password** on the setup page that opens in your browser. Keep the black window open while you use Tower Monitor; closing it stops it.

## Language

The pages are in English and Arabic. They follow your computer's or phone's language; to change it, use the 🌐 menu at the top of the page and pick **English**, **العربية** or **Device language**. Arabic is laid out right to left. Your choice is remembered in that browser.

## SSH on the DWR-921

Tower Monitor reads the modem through the router's SSH login. The setup page switches SSH on by itself when it's off, the same as ticking **SSH** on the router's **System → Telnet/SSH** page. If that doesn't work on your firmware, the setup page shows you how to do it by hand on the router's web page (usually http://192.168.0.1). The username and password are the ones you use to log in to the router's web page.

Only enable it for the LAN, never for the internet (WAN) side.

## config.json

The setup page writes this file for you. Edit it only for the optional settings below.

| Setting | What it is |
|---|---|
| `host` | The DWR-921's address. Default `192.168.0.1` |
| `user`, `password` | The DWR-921 login |
| `at_port` | The modem's command port on the router. Leave as `/tmp/dev/ttyUSB1` unless readings stay empty |
| `poll_seconds` | How often to read the modem (minimum 3) |
| `listen_port` | The port for the dashboard (`8765`) |
| `opencellid_key`, `mcc`, `mnc` | Optional. A free key from [opencellid.org](https://opencellid.org) to find tower positions on the map, and your carrier's mobile country/network code. Leave the key empty to turn it off. When it's on, the tower's ID is sent to OpenCelliD. |
| `tplink` | Optional. Address and login of the TP-Link router, for the Devices page. Leave the password empty to switch the page off. |
| `archer` | Optional. Address and login of an Archer C20 access point. Leave the password empty if you don't have one. |
| `ssh_port` | Optional. Add this if your router's SSH isn't on port 22. |

`config.json` holds your passwords. It's listed in `.gitignore` so it never gets uploaded if you fork this project, but don't share the file itself.

## Tower lock

This is the only part that changes the modem's settings, and only when you press **Lock** or **Remove lock**.

1. You press **Lock** next to a tower. Tower Monitor stores that tower in the modem and switches the lock on.
2. The lock starts when the modem restarts, so the page asks you to **restart the router** (Reboot on its web page, or unplug it for 10 seconds).
3. After the restart, it watches the connection. If the modem can't get online on that tower within a few minutes, it **removes the lock by itself** and asks for one more restart.

Every step, with the modem's raw answers, is written to `lock_actions.log`.

To try the buttons without changing anything, run in dry-run mode (it uses port 8766, and no lock commands are sent):

```
start-windows.bat --dry-run          (Windows)
sh start-mac.command --dry-run       (macOS)
```

Don't run two copies at the same time against the same router: they garble each other's modem readings.

## Limits and blocks on the TP-Link

- **Block** adds an Access Control rule named `blk-<device>` on the TP-Link. The device stays on Wi-Fi but can't reach the internet.
- **Limit** reserves the device's current IP address and adds a Bandwidth Control rule. **Remove limit** removes the rule and keeps the reservation.
- **WR841HP v3** is detected automatically. Enter download, upload or both in Mbit/s. Leave one field empty to send the router's default maximum of zero for that direction. For example, enter 2 for download and 0.5 for upload to set 2,000 and 500 kbit/s. Choose **Change limit** to edit an existing rule.
- The first limit enables Bandwidth Control if it is off. On v3 this sets the total WAN bandwidth to 100 Mbit/s each way and can activate other stored rules. If control is already on, its WAN settings stay in place. Limits apply to traffic routed through the WAN port. In bridge mode, configure limits on the upstream router.
- **Older firmware 3.15.2** ignores the download maximum. Tower Monitor keeps the existing upload cap workaround to slow downloads indirectly. The download speed is approximate.
- Phones and tablets that use a **private (random) Wi-Fi address** look like a new device after reconnecting, so a limit or block stops applying to them. On that device, set the Wi-Fi network's private address to **Off** or **Fixed**.

## Your data stays on your computer

While it runs, Tower Monitor saves these files next to the program. They're all in `.gitignore`.

| File | Contains |
|---|---|
| `tower_log.csv` | Signal readings over time |
| `locations.json` | The location you typed in, and tower positions |
| `device_usage.json`, `device_names.json` | Daily usage per device, and the names you gave them |
| `lock_actions.log`, `device_actions.log` | Every change made to the modem or the TP-Link |
| `activity_log.jsonl` | The activity log (last 14 days) |

Delete them whenever you like; Tower Monitor starts fresh.

The one exception to "nothing is sent to the internet" is the **Share public Wi-Fi** page on a Mac: while it's open, it checks the internet with Apple's own check page (captive.apple.com), the same one macOS uses to find Wi-Fi sign-in pages. On Windows it asks Windows instead, which does its own check.

## Troubleshooting

- **First, open the Activity log** (link at the top of the dashboard or under the setup page). It usually says what went wrong; **Copy report** gives you text to send to whoever helps you.

- **"Router not reachable"**: check that the computer is on the router's network, SSH is enabled, and the password in `config.json` is right. If you started and stopped Tower Monitor several times quickly, the router may refuse new SSH logins for about 5 minutes; wait and it recovers.
- **The page loads but the readings are empty**: your modem may use a different command port. Try `/tmp/dev/ttyUSB2` for `at_port`.
- **"No usable Python was found"**: Python is not installed, or the installer was run without "Add python.exe to PATH". Install it from python.org with that box ticked. The window lists what it did find.
- **Installing fails with "conflicting dependencies"**: the computer has a free-threaded Python (shown as 3.13t). The packages Tower Monitor needs don't support it. `start-windows.bat` skips it when a normal Python is also installed; otherwise install the normal Python from python.org.
- **Reinstall the packages**: delete the `.venv` folder and start again.
- **Run it by hand**: `python3 -m pip install --only-binary=:all: -r requirements.txt`, then `python3 app.py` (Windows: `py -3` instead of `python3`).

## Author

Made by **Ahmed Abuammouna**: [ahmedsam.com](https://ahmedsam.com/) · [App Store](https://apps.apple.com/us/developer/ahmed-abuammouna/id1848106301) · [GitHub](https://github.com/ahmedsam007/). The same links are under **About** in the app.

## License

MIT. See [LICENSE](LICENSE). Use it at your own risk: changing modem settings can leave you without internet until the router is restarted.
