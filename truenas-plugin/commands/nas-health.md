---
description: Run a comprehensive NAS health check covering pool status, disk health, active alerts, and system capacity
---

# NAS Health Check

Perform a full health assessment of the TrueNAS system. This command gathers data from multiple subsystems and produces a consolidated health report.

## Step 1: Gather Pool Status

Call `list_pools` to retrieve all ZFS pool information. For each pool, note:

- Pool name and overall health status (ONLINE, DEGRADED, FAULTED, OFFLINE)
- Virtual device (vdev) topology and redundancy level (mirror, raidz1, raidz2, raidz3)
- Last scrub date and result
- Any read, write, or checksum errors on individual disks

If any pool is not ONLINE, flag it as a critical finding.

## Step 2: Check Disk Health

Call `get_disk_health` to pull SMART data for all physical disks. Evaluate:

- Overall SMART status (PASSED or FAILED)
- Reallocated sector count — warn if greater than zero
- Current pending sector count — warn if greater than zero
- Temperature — warn if above 45C for HDDs or 70C for SSDs
- Power-on hours — note drives exceeding 40,000 hours as aging

Cross-reference disks against pool membership from Step 1 to identify which pool would be affected by a disk failure.

## Step 3: Review Active Alerts

Call `get_alerts` to retrieve all current system alerts. Categorize them by severity:

- **CRITICAL**: Requires immediate attention (e.g., pool degraded, disk failure, UPS on battery)
- **WARNING**: Should be addressed soon (e.g., high CPU temperature, certificate expiring, update available)
- **INFO**: Informational notices that can be acknowledged

List each alert with its timestamp, source, and recommended action.

## Step 4: System Overview

Call `get_system_info` to collect general system information:

- TrueNAS version and uptime
- CPU and memory utilization
- Network interface status
- Boot pool health

## Step 5: Generate Report

Compile all findings into a structured health report with these sections:

### Overall Status
Assign a single status: HEALTHY, WARNING, or CRITICAL based on the worst finding.

### Pool Health Summary
Table of pools with name, status, capacity used/available, and error counts.

### Disk Health Summary
Table of disks with serial number, pool membership, SMART status, temperature, and age.

### Active Alerts
Numbered list of alerts ordered by severity.

### Recommendations
Actionable recommendations based on findings. Examples:
- Replace failing disk in pool X
- Schedule scrub for pool Y (last scrub was over 30 days ago)
- Dismiss informational alerts that have been reviewed
- Consider adding capacity if any pool exceeds 80% utilization

## Local Fallback

When running directly on TrueNAS, supplement MCP data with local commands:

```bash
zpool status -v
smartctl -a /dev/sdX
midclt call alert.list
midclt call system.info
```

These provide additional detail such as verbose vdev error logs and raw SMART attributes.
