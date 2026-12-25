# TESmart HDMI KVM Switch (`tesmart_kvm`)

Home Assistant custom integration for LAN-enabled TESmart HDMI KVM switches (such as the `HKS801-P23` 8x1) using short-lived TCP connections on port `5000`.

## Features

- **Active Input (`select`)**: Polls the active input via `AA BB 03 10 00 EE` and switches inputs via `AA BB 03 01 <01..08> EE`, with customizable input labels in the UI.
- **Controller Settings (`switch` / `select`)**:
  - **Buzzer** (`switch`, `assumed_state` + state restore)
  - **Auto Input Detect** (`switch`, `assumed_state` + state restore)
  - **LED Display Timeout** (`select`: `10s`, `30s`, `Never`, `assumed_state` + state restore)
- **UI Config, Options & Reconfigure Flow**: Configure host, port, and custom input names without YAML edits.

## Installation (HACS)

1. In HACS, add this repository as a **Custom repository** (Category: **Integration**).
2. Download **TESmart HDMI KVM Switch** and restart Home Assistant.
3. Add the integration under **Settings → Devices & services → Add integration → TESmart HDMI KVM Switch**.
