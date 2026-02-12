#!/usr/bin/env python3
"""
Home Assistant Status Widget
Quick CLI tool to check HA entities, services, and system status
"""

import requests
import json
import argparse
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
import time

class HAStatusWidget:
    def __init__(self, url=None, token=None, timeout=10):
        self.url = url or os.getenv('HA_URL', 'https://bxbebqgpsk8pen6w78bbp90jcmmxmigz.ui.nabu.casa')
        self.token = token or os.getenv('HA_TOKEN')
        self.timeout = timeout
        self.session = requests.Session()
        
        if not self.token:
            self._load_config()
        
        if not self.token:
            print("❌ Error: No Home Assistant token found")
            print("Set HA_TOKEN environment variable or create ~/.config/ha-status/config")
            sys.exit(1)
            
        self.session.headers.update({
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        })

    def _load_config(self):
        """Load configuration from ~/.config/ha-status/config"""
        config_path = Path.home() / '.config' / 'ha-status' / 'config'
        if config_path.exists():
            try:
                with open(config_path) as f:
                    for line in f:
                        if line.startswith('HA_TOKEN='):
                            self.token = line.split('=', 1)[1].strip()
                        elif line.startswith('HA_URL='):
                            self.url = line.split('=', 1)[1].strip()
            except Exception as e:
                print(f"⚠️ Warning: Could not read config file: {e}")

    def _api_call(self, endpoint):
        """Make API call to Home Assistant"""
        try:
            url = f"{self.url.rstrip('/')}/api{endpoint}"
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"❌ API Error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"❌ JSON Error: {e}")
            return None

    def check_status(self):
        """Check overall Home Assistant status"""
        print("🏠 Home Assistant Status")
        print("=" * 40)
        
        # API status check
        status = self._api_call('/')
        if status:
            print(f"✅ API: Connected ({status.get('message', 'OK')})")
        else:
            print("❌ API: Connection failed")
            return
        
        # Config info
        config = self._api_call('/config')
        if config:
            print(f"📍 Location: {config.get('location_name', 'Unknown')}")
            print(f"🏠 Name: {config.get('installation_name', 'Home Assistant')}")
            print(f"🌍 Timezone: {config.get('time_zone', 'Unknown')}")
            print(f"🔢 Version: {config.get('version', 'Unknown')}")
            print(f"🌐 External URL: {config.get('external_url', 'Not configured')}")

    def list_entities(self, filter_domain=None, filter_state=None, include_unavailable=False):
        """List all entities or filter by domain/state"""
        states = self._api_call('/states')
        if not states:
            return
            
        print(f"🏷️  Entities" + (f" ({filter_domain})" if filter_domain else ""))
        print("=" * 50)
        
        # Group by domain
        domains = {}
        for entity in states:
            entity_id = entity['entity_id']
            domain = entity_id.split('.')[0]
            
            # Apply filters
            if filter_domain and domain != filter_domain:
                continue
            if filter_state and entity['state'] != filter_state:
                continue
            if not include_unavailable and entity['state'] in ['unavailable', 'unknown']:
                continue
                
            if domain not in domains:
                domains[domain] = []
            domains[domain].append(entity)
        
        # Display grouped results
        for domain in sorted(domains.keys()):
            entities = domains[domain]
            print(f"\n📁 {domain.upper()} ({len(entities)})")
            
            for entity in sorted(entities, key=lambda x: x['entity_id']):
                state = entity['state']
                name = entity['attributes'].get('friendly_name', entity['entity_id'])
                
                # Color coding for common states
                if state == 'on':
                    state_display = "🟢 on"
                elif state == 'off':
                    state_display = "🔴 off"
                elif state == 'unavailable':
                    state_display = "⚪ unavailable"
                elif state == 'unknown':
                    state_display = "⚫ unknown"
                elif state in ['home', 'connected', 'ok']:
                    state_display = f"🟢 {state}"
                elif state in ['away', 'not_home', 'disconnected']:
                    state_display = f"🟡 {state}"
                elif 'error' in state.lower() or state in ['failed']:
                    state_display = f"🔴 {state}"
                else:
                    state_display = f"🔵 {state}"
                    
                print(f"  {name:<30} {state_display}")
                
                # Show additional useful attributes
                attrs = entity['attributes']
                if domain == 'sensor' and 'unit_of_measurement' in attrs:
                    unit = attrs['unit_of_measurement']
                    if unit:
                        print(f"    {'└─ ' + unit:<30}")
                elif domain == 'climate':
                    temp = attrs.get('current_temperature')
                    target = attrs.get('temperature')
                    if temp or target:
                        temp_info = []
                        if temp: temp_info.append(f"current: {temp}°")
                        if target: temp_info.append(f"target: {target}°")
                        print(f"    {'└─ ' + ', '.join(temp_info):<30}")

    def show_services(self):
        """Show available services"""
        services = self._api_call('/services')
        if not services:
            return
            
        print("🔧 Available Services")
        print("=" * 40)
        
        for domain in sorted(services, key=lambda x: x['domain']):
            domain_name = domain['domain']
            print(f"\n📁 {domain_name.upper()}")
            
            for service in sorted(domain['services'], key=lambda x: x.get('service', '')):
                service_name = service.get('service', 'unknown')
                description = service.get('description', '(no description)')
                print(f"  {service_name:<20} {description}")

    def quick_overview(self):
        """Show a quick overview of key entities"""
        states = self._api_call('/states')
        if not states:
            return
            
        print("⚡ Quick Overview")
        print("=" * 40)
        
        # Count by domain
        domains = {}
        unavailable = 0
        
        for entity in states:
            domain = entity['entity_id'].split('.')[0]
            domains[domain] = domains.get(domain, 0) + 1
            
            if entity['state'] in ['unavailable', 'unknown']:
                unavailable += 1
        
        # Show summary
        total = len(states)
        print(f"📊 Total entities: {total}")
        if unavailable > 0:
            print(f"⚠️ Unavailable: {unavailable}")
        
        print(f"\n📁 By Domain:")
        for domain, count in sorted(domains.items(), key=lambda x: x[1], reverse=True):
            print(f"  {domain:<15} {count:>3}")
            
        # Show key entities
        print(f"\n🔑 Key Status:")
        key_entities = [
            'sun.sun',
            'weather.',
            'person.',
            'device_tracker.',
            'climate.',
            'light.',
        ]
        
        for pattern in key_entities:
            matches = [e for e in states if e['entity_id'].startswith(pattern)]
            if matches:
                domain = pattern.replace('.', '').upper()
                if len(matches) == 1:
                    entity = matches[0]
                    state = entity['state']
                    name = entity['attributes'].get('friendly_name', entity['entity_id'])
                    print(f"  {domain:<12} {name}: {state}")
                else:
                    on_count = len([e for e in matches if e['state'] == 'on'])
                    print(f"  {domain:<12} {on_count}/{len(matches)} on")

    def watch_entity(self, entity_id, interval=5):
        """Watch a specific entity for changes"""
        print(f"👀 Watching {entity_id} (press Ctrl+C to stop)")
        print("=" * 50)
        
        last_state = None
        try:
            while True:
                states = self._api_call('/states')
                if not states:
                    time.sleep(interval)
                    continue
                    
                entity = next((e for e in states if e['entity_id'] == entity_id), None)
                if not entity:
                    print(f"❌ Entity {entity_id} not found")
                    break
                    
                current_state = entity['state']
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                if last_state is None or current_state != last_state:
                    name = entity['attributes'].get('friendly_name', entity_id)
                    print(f"[{timestamp}] {name}: {current_state}")
                    last_state = current_state
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n👋 Stopped watching")

def create_config():
    """Create configuration file"""
    config_dir = Path.home() / '.config' / 'ha-status'
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / 'config'
    
    print("🔧 Creating Home Assistant configuration...")
    
    url = input("Enter HA URL (default: https://bxbebqgpsk8pen6w78bbp90jcmmxmigz.ui.nabu.casa): ").strip()
    if not url:
        url = "https://bxbebqgpsk8pen6w78bbp90jcmmxmigz.ui.nabu.casa"
    
    token = input("Enter HA access token: ").strip()
    if not token:
        print("❌ Token is required")
        sys.exit(1)
    
    with open(config_file, 'w') as f:
        f.write(f"HA_URL={url}\n")
        f.write(f"HA_TOKEN={token}\n")
    
    print(f"✅ Configuration saved to {config_file}")
    print("You can now run 'ha-status' commands")

def main():
    parser = argparse.ArgumentParser(description="Home Assistant Status Widget")
    parser.add_argument('--url', help='Home Assistant URL')
    parser.add_argument('--token', help='Access token')
    parser.add_argument('--timeout', type=int, default=10, help='Request timeout')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Status command
    subparsers.add_parser('status', help='Show overall HA status')
    
    # Entities command
    entities_parser = subparsers.add_parser('entities', help='List entities')
    entities_parser.add_argument('--domain', help='Filter by domain (e.g., light, sensor)')
    entities_parser.add_argument('--state', help='Filter by state (e.g., on, off)')
    entities_parser.add_argument('--unavailable', action='store_true', help='Include unavailable entities')
    
    # Services command
    subparsers.add_parser('services', help='List available services')
    
    # Overview command
    subparsers.add_parser('overview', help='Quick overview')
    
    # Watch command
    watch_parser = subparsers.add_parser('watch', help='Watch entity for changes')
    watch_parser.add_argument('entity_id', help='Entity ID to watch')
    watch_parser.add_argument('--interval', type=int, default=5, help='Polling interval in seconds')
    
    # Config command
    subparsers.add_parser('config', help='Create configuration file')
    
    args = parser.parse_args()
    
    if args.command == 'config':
        create_config()
        return
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize widget
    try:
        widget = HAStatusWidget(args.url, args.token, args.timeout)
    except SystemExit:
        return
    
    # Execute command
    if args.command == 'status':
        widget.check_status()
    elif args.command == 'entities':
        widget.list_entities(args.domain, args.state, args.unavailable)
    elif args.command == 'services':
        widget.show_services()
    elif args.command == 'overview':
        widget.quick_overview()
    elif args.command == 'watch':
        widget.watch_entity(args.entity_id, args.interval)

if __name__ == '__main__':
    main()