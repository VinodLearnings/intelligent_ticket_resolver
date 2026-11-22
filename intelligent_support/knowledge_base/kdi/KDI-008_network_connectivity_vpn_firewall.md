# KDI-008: Network Connectivity, VPN, and Corporate Firewall Issues

## Problem Description
Application or cloud sync fails to connect in corporate office environments. Customer reports connection timeouts, proxy authentication failures, or VPN conflicts preventing access to cloud services.

## Root Cause Analysis
- **Proxy interception**: Corporate HTTP/HTTPS proxy requiring authentication — application not configured to use system proxy or proxy PAC file.
- **Deep Packet Inspection (DPI)**: Corporate firewall performing SSL inspection, breaking pinned TLS certificates.
- **DNS resolution block**: Internal DNS resolver blocking `*.supportcorp.com` or `*.cloudsync.internal` domains.
- **Port blocking**: Corporate firewall blocking outbound ports 443 or 8883 (MQTT) used by the sync service.
- **VPN split-tunnel conflict**: VPN routing all traffic through corporate gateway — cloud sync traffic blocked by corporate internet policy.

## Required Endpoints & Ports (Allowlist for IT Admins)

| Endpoint                        | Port | Protocol | Purpose                        |
|--------------------------------|------|----------|-------------------------------|
| `api.supportcorp.com`           | 443  | HTTPS    | Core API                      |
| `sync.cloudsync.internal`       | 443  | HTTPS    | File sync engine              |
| `auth.identity.supportcorp.com` | 443  | HTTPS    | OAuth & SSO authentication    |
| `updates.supportcorp.com`       | 443  | HTTPS    | Auto-update service           |
| `telemetry.supportcorp.com`     | 443  | HTTPS    | Optional crash reporting      |
| `mqtt.supportcorp.com`          | 8883 | MQTT/TLS | Real-time push notifications  |

## Verified Step-by-Step Resolution

### Step 1: Proxy Configuration
1. App Settings → Advanced → Network → Enable "Use system proxy settings".
2. If proxy requires authentication: Enter proxy URL (`http://proxy.corp:3128`), username, and password.
3. Test connectivity: App → Diagnostics → Run Connection Test.

### Step 2: SSL Certificate Pinning Exception
- If corporate firewall performs SSL inspection: IT Admin must add `*.supportcorp.com` to SSL inspection bypass list.
- Alternatively, disable certificate pinning for managed enterprise deployments via MDM policy flag `disable_cert_pinning=true`.

### Step 3: DNS Override
- If DNS block is suspected: Temporarily configure `8.8.8.8` (Google DNS) or `1.1.1.1` (Cloudflare DNS) on the test machine.
- If this resolves the issue, advise IT admin to add supportcorp domains to internal DNS allowlist.

### Step 4: VPN Split-Tunnel
- Configure VPN client to exclude `api.supportcorp.com` and `sync.cloudsync.internal` subnets from tunnel.
- Share the IT Admin Network Guide (linked in admin documentation portal) with customer's network team.

## Authoritative Customer Response Template
"The connectivity issue is likely caused by your corporate network's proxy or firewall settings. To resolve this, please ask your IT administrator to allowlist the following endpoints on port 443: api.supportcorp.com and sync.cloudsync.internal. If your environment uses SSL inspection, these domains should also be added to the SSL bypass list. Full IT Admin network configuration guide: https://supportcorp.com/docs/network-config"
