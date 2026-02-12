# Home Assistant Status Widget

Quick CLI tool for checking Home Assistant entities, services, and system status from the terminal.

## Installation

```bash
# Clone and install
git clone https://github.com/wortmanb/ha-status-widget.git
cd ha-status-widget
ln -sf $(pwd)/ha-status.py ~/bin/ha-status
```

## Configuration

First run:
```bash
ha-status config
```

This creates `~/.config/ha-status/config` with your HA URL and access token.

Alternatively, set environment variables:
```bash
export HA_URL="https://your-ha-instance.com"
export HA_TOKEN="your_access_token_here"
```

## Commands

### Overall Status
```bash
ha-status status
```
Shows API connectivity, location, version, and basic system info.

### Quick Overview
```bash
ha-status overview
```
Entity counts by domain, unavailable entities, and key status at a glance.

### List Entities
```bash
# All entities (excludes unavailable by default)
ha-status entities

# Filter by domain
ha-status entities --domain light
ha-status entities --domain sensor

# Filter by state
ha-status entities --state on
ha-status entities --state unavailable --unavailable

# Specific combinations
ha-status entities --domain person --unavailable
```

### Available Services
```bash
ha-status services
```
Lists all available HA services by domain.

### Watch Entity Changes
```bash
# Watch a specific entity for real-time changes
ha-status watch light.living_room
ha-status watch sensor.temperature --interval 10
```
Press `Ctrl+C` to stop watching.

## Sample Output

### Overview
```
⚡ Quick Overview
========================================
📊 Total entities: 127
⚠️ Unavailable: 3

📁 By Domain:
  sensor          43
  light           28
  switch          19
  binary_sensor   12
  person           8
  device_tracker  7
  climate          4
  weather          2
  sun              1
  zone             3

🔑 Key Status:
  SUN          Sun: above_horizon
  PERSON       2/2 home
  LIGHT        12/28 on
  CLIMATE      Living Room: heat
```

### Entity Listing (excerpt)
```
🏷️  Entities (light)
==================================================

📁 LIGHT (28)
  Living Room Ceiling        🟢 on
  Kitchen Under Cabinet      🔴 off
  Bedroom Lamp               🟢 on
  Office Desk Light          🔴 off
```

### Status Check
```
🏠 Home Assistant Status
========================================
✅ API: Connected (API running)
📍 Location: Home
🏠 Name: Home Assistant
🌍 Timezone: America/New_York
🔢 Version: 2024.2.1
🌐 External URL: https://my-home.nabu.casa
```

## Features

- 🚀 **Fast & Lightweight** - Zero external dependencies (requests only)
- 🎨 **Rich Terminal Output** - Color-coded states, emojis, organized display
- 🔍 **Flexible Filtering** - By domain, state, availability
- 👀 **Real-time Monitoring** - Watch entities for changes
- ⚙️ **Easy Configuration** - Simple config file or environment variables
- 🏠 **Complete Coverage** - Status, entities, services, system info

## Use Cases

- **Morning Routine**: `ha-status overview` - quick system health check
- **Device Debugging**: `ha-status entities --state unavailable` - find problematic devices
- **Service Discovery**: `ha-status services` - see what's available for automation
- **Live Monitoring**: `ha-status watch sensor.motion_sensor` - debug sensor behavior
- **Domain Focus**: `ha-status entities --domain climate` - check all thermostats

## Requirements

- Python 3.8+
- `requests` library (standard in most Python installations)
- Home Assistant with API access
- Long-lived access token from HA

## Token Setup

1. In Home Assistant, go to **Profile** → **Security** → **Long-lived access tokens**
2. Click **Create Token**
3. Give it a name (e.g., "CLI Status Widget")
4. Copy the token and save it securely
5. Use `ha-status config` or set `HA_TOKEN` environment variable

## Tech Details

- **Language**: Python 3.8+
- **Dependencies**: `requests` (stdlib)
- **Config**: `~/.config/ha-status/config`
- **API**: Home Assistant REST API
- **Size**: ~13KB single file
- **Performance**: Concurrent API calls, efficient filtering

---

Built during Friday's nightly build session 🐱