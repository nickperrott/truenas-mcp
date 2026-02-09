---
description: Review ZFS scrub status and history for all pools — check for errors, verify schedules, and assess data integrity
---

# Scrub Status Review

Review the ZFS scrub status for all pools to ensure data integrity verification is running on schedule and completing without errors.

## Background: Why Scrubs Matter

ZFS scrubs read every block on every disk in a pool and verify checksums against the metadata tree. This is the primary mechanism for detecting:

- **Bit rot**: Silent data corruption on disk that has not yet been read
- **Firmware bugs**: Disk firmware returning incorrect data
- **Hardware degradation**: Sectors becoming unreliable before full failure
- **Phantom writes**: Writes that the disk reported as successful but never persisted

Without regular scrubs, corruption can spread undetected. If enough copies of data become corrupted before detection, the data is permanently lost even in a redundant pool.

## Step 1: Gather Pool Status

Call `list_pools` to retrieve all pool information including scrub history. For each pool, extract:

- **Last scrub start time**: When the most recent scrub began
- **Last scrub end time**: When it completed
- **Last scrub duration**: How long the scrub took
- **Errors found**: Number of checksum, read, or write errors detected during scrub
- **Errors repaired**: Number of errors that ZFS was able to automatically repair from redundancy
- **Scrub state**: Whether a scrub is currently running, and if so, its progress percentage

## Step 2: Evaluate Scrub Schedule Compliance

For each pool, assess whether scrubs are running on an appropriate schedule:

| Pool | Last Scrub | Days Ago | Schedule | Status |
|------|------------|----------|----------|--------|
| tank | 2024-01-10 | 5 | Weekly | On Schedule |
| backup | 2023-12-01 | 45 | Monthly | OVERDUE |

Guidelines for scrub frequency:
- **Consumer/small pools**: At least monthly
- **Enterprise/large pools**: At least weekly, ideally bi-weekly for large pools (>50TB) since scrubs take longer
- **Pools with older disks (>30,000 power-on hours)**: Weekly scrubs recommended due to higher failure probability

Flag any pool where the last scrub was more than 35 days ago as **OVERDUE**.

## Step 3: Error Analysis

If any errors were found during scrubs, analyze them:

### Repaired Errors
Errors that ZFS detected and corrected using redundant copies:
- Small numbers (< 10) may indicate an isolated event or a single bad sector
- Recurring repaired errors on the same disk suggest the disk is developing problems
- A sudden spike in repaired errors warrants immediate disk health investigation

### Unrepaired Errors
Errors that ZFS detected but could not correct (insufficient redundancy or all copies corrupted):
- **Any unrepaired error is a data loss event** — investigate immediately
- Identify which files are affected if possible
- Check if affected data exists in backups or snapshots
- The affected disk should be replaced and the pool resilvered

### Error Trend
If multiple scrub results are available, look for trends:
- Increasing error counts across successive scrubs indicate worsening disk health
- Consistent zero-error scrubs indicate healthy storage

## Step 4: Scrub Performance

Evaluate scrub performance:

- **Duration**: Is the scrub completing in a reasonable time? Very long scrubs on small pools may indicate disk performance issues.
- **Throughput**: Calculate approximate scrub throughput (pool size / duration). Low throughput may indicate overloaded disks or failing hardware.
- **Impact**: If the system reports high I/O wait during scrubs, suggest scheduling scrubs during off-peak hours.

## Step 5: Recommendations

Based on the review, provide recommendations:

1. **Schedule missing scrubs**: For any pool without a configured scrub schedule, recommend setting one up through the TrueNAS UI under Data Protection > Scrub Tasks.
2. **Investigate errors**: For any pool with new errors since the last review, recommend running `get_disk_health` on the affected disks.
3. **Replace suspect disks**: If errors are increasing on a specific disk, recommend proactive replacement before failure.
4. **Optimize timing**: If scrubs are impacting production workloads, suggest adjusting the schedule to off-peak hours (e.g., Sunday 2:00 AM).
5. **Consider resilver priority**: After replacing a disk, ensure resilver priority is set appropriately to minimize the vulnerability window.

## Local Commands

When running directly on TrueNAS:

```bash
# Detailed scrub status for all pools
zpool status -v

# Scrub history
zpool history tank | grep scrub

# Start a manual scrub
zpool scrub tank

# Check scrub progress
zpool status tank | grep scan

# View scrub schedule via midclt
midclt call pool.scrub.query

# Check resilver status after disk replacement
zpool status tank | grep resilver
```
