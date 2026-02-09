---
description: Guided troubleshooting workflow for TrueNAS issues — diagnose pool problems, performance issues, share failures, and alert resolution
---

# NAS Troubleshooting

A structured troubleshooting workflow that accepts a symptom description as `$ARGUMENTS` and systematically investigates the root cause.

If `$ARGUMENTS` is empty, ask the user to describe the problem they are experiencing.

## Step 1: Classify the Symptom

Parse `$ARGUMENTS` and classify the issue into one of these categories:

### Category A: Pool/Disk Issues
Keywords: degraded, faulted, offline, failed, error, resilver, scrub, disk, drive, SMART, checksum
- Pool showing degraded or faulted status
- Disk failure or SMART warnings
- Scrub or resilver errors
- Checksum errors in pool status

### Category B: Performance Issues
Keywords: slow, performance, latency, throughput, speed, hang, freeze, timeout, lag
- Slow file transfers
- High latency on shares
- System unresponsiveness
- Application timeouts

### Category C: Share/Access Issues
Keywords: permission, access, denied, connect, mount, SMB, NFS, share, login, authentication
- Cannot connect to SMB or NFS share
- Permission denied errors
- Authentication failures
- Share not visible to clients

### Category D: Capacity Issues
Keywords: full, space, capacity, quota, out of space, no space, disk full, write failed
- Pool running out of space
- Write failures due to capacity
- Quota exceeded
- Unexpected space consumption

### Category E: Alert Resolution
Keywords: alert, warning, notification, critical, error message
- System alerts that need investigation
- Recurring alerts
- Alert storms

## Step 2: Initial Data Collection

Regardless of category, always gather baseline data:

1. Call `get_system_info` — check uptime (recent reboot may be relevant), version, resource utilization
2. Call `get_alerts` — check for active alerts related to the symptom
3. Call `list_pools` — check overall pool health

## Step 3: Category-Specific Investigation

### For Category A: Pool/Disk Issues

Launch the **pool-investigator** agent to perform deep analysis:

- Call `get_disk_health` for all disks in the affected pool
- Check for patterns in SMART data (reallocated sectors, pending sectors, temperature)
- Review scrub history for error trends
- Assess resilver progress if a disk was replaced
- Determine if the issue is a single disk, controller, or cable problem

Key questions to investigate:
- Is the pool still redundant or is data at risk?
- Has the disk been failing gradually (increasing SMART errors) or was it sudden?
- Are multiple disks from the same batch showing similar symptoms?

### For Category B: Performance Issues

Launch the **pool-investigator** agent and **log-analyzer** agent:

- Check pool fragmentation via `list_pools`
- Review dataset record sizes versus workload (mismatched record size is a common cause)
- Check if a scrub or resilver is currently running (these consume I/O bandwidth)
- Examine CPU and memory utilization from `get_system_info`
- Look for network saturation if the issue is with remote access

Common causes:
- Pool over 80% full (ZFS performance cliff)
- Scrub running during peak hours
- Incorrect record size for workload
- Network bottleneck (1GbE vs data rate needed)
- Insufficient RAM for ZFS ARC cache

### For Category C: Share/Access Issues

Launch the **share-auditor** agent:

- Call `list_smb_shares` or `list_nfs_shares` depending on the protocol
- Verify the share exists and is enabled
- Check dataset permissions and ACL type
- Verify the share service (SMB/NFS) is running
- Check network connectivity and firewall rules
- Verify user authentication configuration

Common causes:
- ACL type mismatch (POSIX ACL on SMB share or vice versa)
- Service not running or not started after reboot
- Firewall blocking ports (445 for SMB, 2049 for NFS)
- DNS resolution failure for Active Directory environments
- Incorrect maproot/mapall configuration for NFS

### For Category D: Capacity Issues

Launch the **storage-planner** agent:

- Call `list_pools` for pool-level capacity
- Call `list_datasets` for dataset-level breakdown
- Call `list_snapshots` to check for snapshot space bloat
- Identify top consumers and recent growth

Common causes:
- Snapshot retention holding deleted data
- A single dataset growing unchecked (no quota)
- Log files or temporary data filling a dataset
- Replication snapshots accumulating
- Deleted files held open by running processes

### For Category E: Alert Resolution

- Call `get_alerts` for full alert details
- Cross-reference alert type with relevant subsystem
- For each alert, determine: Is it actionable? Is it recurring? Can it be safely dismissed?
- Call `dismiss_alert` for alerts that have been investigated and resolved

## Step 4: Resolution

Based on findings, provide:

1. **Root cause**: Clear explanation of what is causing the symptom
2. **Immediate action**: Steps to resolve or mitigate the issue now
3. **Prevention**: Configuration changes to prevent recurrence
4. **Monitoring**: What to watch going forward

## Local Commands for Troubleshooting

When running on TrueNAS directly, these commands provide deeper diagnostic data:

```bash
# Pool status with verbose error details
zpool status -v

# Recent system logs
tail -500 /var/log/syslog | grep -i error

# Disk I/O statistics
iostat -xz 5

# ARC (cache) statistics
arc_summary

# Network statistics
netstat -an | grep -E '(445|2049)'

# SMB service status
midclt call service.query '[["service","=","cifs"]]'

# NFS service status
midclt call service.query '[["service","=","nfs"]]'

# Check running processes holding files
lsof +D /mnt/tank/dataset

# dmesg for hardware errors
dmesg | tail -100
```

## Escalation

If the troubleshooting workflow cannot identify the root cause:

1. Gather all diagnostic data collected during investigation
2. Check TrueNAS community forums and Jira for known issues matching the symptoms
3. Recommend opening a support ticket with iXsystems (for TrueNAS Enterprise) with the diagnostic bundle
4. Suggest running `freenas-debug` to generate a full debug bundle for support analysis
