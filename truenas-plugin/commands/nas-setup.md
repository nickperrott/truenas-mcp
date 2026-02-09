---
description: Guided initial NAS setup walkthrough — configure pools, datasets, shares, snapshots, and alerts step by step
---

# NAS Setup Wizard

An interactive, multi-step guide for setting up a new TrueNAS system or reviewing the configuration of an existing one. This command walks through each major subsystem and helps the user make informed decisions.

## Prerequisites

Before starting, gather current system state:

1. Call `get_system_info` to determine TrueNAS version, hardware, and current configuration state.
2. Call `list_pools` to check if any pools already exist.
3. Call `get_alerts` to see if there are any pre-existing issues that should be addressed first.

If critical alerts exist, warn the user and recommend resolving them before proceeding with setup.

## Phase 1: Storage Pool Design

Ask the user about their storage goals:

- **What workloads will this NAS serve?** (file storage, media streaming, virtual machines, backups, databases)
- **How many disks are available?** (list detected disks via `get_disk_health`)
- **What is the priority: capacity, performance, or redundancy?**

Based on answers, recommend a pool topology:

| Disks | Capacity Priority | Balanced | Redundancy Priority |
|-------|-------------------|----------|---------------------|
| 2     | Mirror (50% capacity) | Mirror | Mirror |
| 3     | RAIDZ1 (67% capacity) | RAIDZ1 | RAIDZ1 (3-way if critical) |
| 4     | RAIDZ1 (75% capacity) | RAIDZ1 or 2x mirror | RAIDZ2 (50% capacity) |
| 6     | RAIDZ1 (83% capacity) | RAIDZ2 (67% capacity) | 3x mirror or RAIDZ2 |
| 8     | 2x RAIDZ1 | 2x RAIDZ2 | 2x RAIDZ2 or RAIDZ3 |
| 12+   | 3x RAIDZ1 | 2x RAIDZ2 | 2x RAIDZ3 |

Explain the trade-offs clearly:
- RAIDZ1 survives one disk failure (risky with large disks due to long resilver times)
- RAIDZ2 survives two disk failures (recommended minimum for drives >4TB)
- RAIDZ3 survives three disk failures (for mission-critical data)
- Mirrors provide the best random I/O performance and fastest resilver

**Important**: Pool creation is a destructive operation. This guide provides recommendations only — the user should create the pool through the TrueNAS UI.

## Phase 2: Dataset Structure

After pools are established (or if they already exist), design the dataset hierarchy. Ask about data categories:

Recommend a structure like:

```
tank/
  apps/           # Application data (databases, containers)
  backups/        # Backup targets
  documents/      # User documents
  media/          # Photos, videos, music
    photos/
    videos/
    music/
  shares/         # General file shares
  vms/            # Virtual machine disks
```

For each dataset, recommend properties:
- **Compression**: lz4 for general use, zstd for higher compression on documents/backups, off for pre-compressed media (video, images)
- **Record size**: 128K default, 1M for media streaming, 16K-64K for databases, 128K for VMs
- **Sync**: standard for most, disabled for non-critical workloads needing performance
- **Deduplication**: Generally off unless specific workload benefits (VDI, backup dedup)
- **ACL type**: NFSv4 for SMB shares, POSIX for NFS-only shares
- **Quotas**: Recommend setting quotas to prevent any single dataset from filling the pool

## Phase 3: Sharing Configuration

Based on the user's client environment:

### For Windows/Mac Clients (SMB)
- Create SMB shares for relevant datasets
- Set up user accounts or Active Directory integration
- Configure access-based share enumeration
- Enable recycle bin on shares where appropriate
- Disable guest access unless specifically needed

### For Linux/Unix Clients (NFS)
- Create NFS exports for relevant datasets
- Restrict to specific subnets
- Configure appropriate maproot/mapall settings
- Use NFSv4 with Kerberos for secure environments

### For Mixed Environments
- Recommend separate datasets for SMB and NFS to avoid ACL conflicts
- If sharing the same data is required, carefully configure ACL type compatibility

Use `list_smb_shares` and `list_nfs_shares` to verify configuration after setup.

## Phase 4: Data Protection

### Snapshot Policy
Recommend a snapshot schedule:
- **Frequent data**: Hourly snapshots, keep 24
- **Daily data**: Daily snapshots, keep 30
- **Weekly data**: Weekly snapshots, keep 12
- **Monthly archive**: Monthly snapshots, keep 12

Use `list_snapshots` to verify after configuration.

### Scrub Schedule
Recommend enabling scrub tasks:
- Weekly scrub for pools under 20TB
- Bi-weekly scrub for pools 20-100TB
- Monthly scrub for pools over 100TB

### Replication (if applicable)
Ask if the user has a second TrueNAS system or offsite backup target. If so, recommend configuring ZFS replication for critical datasets.

## Phase 5: Alerting and Monitoring

Call `get_alerts` and recommend configuring:
- Email alert notifications
- SMART monitoring for all disks
- UPS monitoring if a UPS is connected
- Pool capacity warning thresholds (typically 70% and 80%)

## Phase 6: Verification

Run a final check:
1. Call `list_pools` — verify pool health is ONLINE
2. Call `list_datasets` — verify dataset hierarchy matches plan
3. Call `list_smb_shares` and `list_nfs_shares` — verify shares are configured
4. Call `get_disk_health` — verify all disks are healthy
5. Call `get_alerts` — verify no new alerts

Present a summary of the completed setup and next steps for the user.
