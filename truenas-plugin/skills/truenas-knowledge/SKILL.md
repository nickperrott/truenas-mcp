---
name: truenas-knowledge
description: ZFS best practices, TrueNAS conventions, and storage administration knowledge — covering pools, datasets, snapshots, scrubs, compression, quotas, SMART monitoring, share types, and critical safety rules
---

# TrueNAS and ZFS Knowledge Base

This skill provides comprehensive knowledge about ZFS storage administration and TrueNAS conventions. It should be loaded whenever the user is working with TrueNAS systems or ZFS storage.

---

## ZFS Pool Fundamentals

### Pool Topology

A ZFS pool (zpool) is composed of one or more virtual devices (vdevs). Each vdev provides a specific level of redundancy:

- **Stripe (single disk)**: No redundancy. Any disk failure results in total pool loss. Never use for important data.
- **Mirror**: Two or more disks with identical copies of data. Survives N-1 disk failures in an N-way mirror. Best random read performance (reads from all disks). Fastest resilver time.
- **RAIDZ1**: Distributed single-parity across 3-6 disks. Survives one disk failure. Risky with modern large disks (>4TB) because resilver times are long and a second failure during resilver means total loss.
- **RAIDZ2**: Distributed double-parity across 4-8 disks. Survives two disk failures. Recommended minimum for drives larger than 4TB.
- **RAIDZ3**: Distributed triple-parity across 5-10 disks. Survives three disk failures. Recommended for large (>8TB) disks in enterprise environments.

**Critical rule**: All vdevs in a pool should have the same redundancy level. A pool is only as reliable as its weakest vdev. Never mix a mirror vdev with a raidz vdev in the same pool.

**Stripe width**: The optimal number of data disks in a RAIDZ vdev follows the formula: 2^n + parity. Common configurations:
- RAIDZ1: 3, 5, or 9 disks
- RAIDZ2: 4, 6, or 10 disks
- RAIDZ3: 5, 7, or 11 disks

### Special Vdevs

- **SLOG (Separate ZFS Intent Log)**: An SSD vdev that accelerates synchronous writes. Only benefits workloads with synchronous write requirements (NFS with sync=always, databases with fsync). Must be mirrored — loss of SLOG during a power event can lose in-flight transactions.
- **L2ARC (Level 2 Adaptive Replacement Cache)**: An SSD vdev that extends the read cache beyond RAM. Only useful when the ARC (RAM cache) hit rate is already high and working set exceeds RAM. Consumes RAM for its index (approximately 80 bytes per cached block).
- **Special (Metadata) Vdev**: An SSD vdev that stores metadata and optionally small files. Dramatically improves metadata-heavy operations (listing directories, finding files). Must have the same redundancy as the data vdevs.

### Pool Properties

Key pool-level properties:
- `autoexpand=on`: Allows the pool to grow when disks are replaced with larger ones.
- `autoreplace=on`: Automatically replaces a disk if a spare is available.
- `failmode=continue`: The pool continues in degraded mode on failure rather than suspending all I/O.

---

## Dataset Management

### Dataset Hierarchy

Datasets are ZFS's filesystem-level unit. They support:
- Independent properties (compression, quota, snapshots, ACLs)
- Hierarchical inheritance (child datasets inherit parent properties by default)
- Independent mount points

Design dataset hierarchies to match administrative boundaries:
```
tank/
  apps/
    postgres/          recordsize=16K, compression=lz4
    nextcloud/         recordsize=128K, compression=zstd
  media/
    photos/            recordsize=1M, compression=off
    videos/            recordsize=1M, compression=off
  shares/
    documents/         recordsize=128K, compression=zstd
    projects/          recordsize=128K, compression=lz4
  backups/
    server1/           recordsize=128K, compression=zstd-3
    server2/           recordsize=128K, compression=zstd-3
```

### Key Dataset Properties

#### compression
- **lz4** (recommended default): Extremely fast, low CPU overhead. Automatically detects incompressible data and passes it through without wasting CPU. Always enable lz4 unless there is a specific reason not to.
- **zstd**: Higher compression ratios than lz4, adjustable levels (1-19). Level 3 is a good balance. Useful for archival/backup workloads.
- **gzip**: Legacy option, generally superseded by zstd. Higher CPU usage for similar ratios.
- **off**: Only disable compression for data that is already compressed (encrypted files, compressed media formats like MP4/JPEG/MP3).

**Best practice**: Always enable compression. Even on incompressible data, lz4 adds negligible overhead due to its early-abort feature.

#### recordsize
The maximum block size for the dataset. ZFS will use smaller blocks if the file is smaller than the record size.
- **128K (default)**: Good for general file storage, streaming reads/writes.
- **1M**: Excellent for large sequential workloads (media streaming, large file storage). Reduces metadata overhead.
- **64K**: Balance between sequential and random I/O.
- **16K**: Match InnoDB page size for MySQL/MariaDB.
- **8K**: Match PostgreSQL default page size.

Changing recordsize only affects newly written data. Existing data retains its original record size.

#### atime
- **off** (recommended): Disables access time updates. Reading a file no longer triggers a metadata write. Reduces unnecessary write amplification.
- **on**: Updates access time on every read. Rarely needed unless specific compliance requirements mandate it.

#### sync
- **standard** (default): Synchronous writes are flushed to the ZIL on the SLOG or main pool. Safe default.
- **disabled**: Synchronous writes are treated as asynchronous. Improves performance but data written in the last few seconds can be lost on power failure. Acceptable for scratch/temp datasets.
- **always**: All writes are treated as synchronous. Maximum safety but lowest performance.

#### quota and refquota
- **quota**: Limits total space a dataset and its descendants can consume.
- **refquota**: Limits space only for the dataset itself, excluding snapshots and children. Useful when you want to cap user-visible data but allow snapshots to grow.

#### reservation and refreservation
- **reservation**: Guarantees minimum space for a dataset and its descendants.
- **refreservation**: Guarantees space for the dataset itself. Commonly set to match the volume size for zvols to prevent thin-provisioning overcommit issues.

---

## Snapshots

### How Snapshots Work

ZFS snapshots are point-in-time, read-only copies of a dataset. They are created instantly (O(1) operation) because ZFS uses copy-on-write: taking a snapshot simply preserves the current block pointers.

Space consumption:
- A new snapshot consumes zero additional space.
- As data changes, the snapshot holds references to the old blocks.
- The **used** property of a snapshot shows space uniquely held by that snapshot (freed when the snapshot is destroyed).
- The **referenced** property shows total data accessible from the snapshot.

### Snapshot Best Practices

1. **Always snapshot before destructive operations**: Before deleting files, changing dataset properties, upgrading applications, or running database migrations.
2. **Naming convention**: Use descriptive names with timestamps: `dataset@auto-2024-01-15-020000`, `dataset@pre-upgrade-v2.3`, `dataset@manual-migration-rollback`.
3. **Retention policy**: Implement automatic pruning. Common policy:
   - Keep hourly snapshots for 24 hours
   - Keep daily snapshots for 30 days
   - Keep weekly snapshots for 12 weeks
   - Keep monthly snapshots for 12 months
4. **Monitor snapshot space**: Snapshots can accumulate significant space if data churn is high. Regularly review snapshot space consumption.
5. **Snapshot holds**: Use `zfs hold` to prevent critical snapshots from being automatically pruned.

### Snapshot Operations via MCP

- `list_snapshots` — Enumerate existing snapshots with metadata
- `create_snapshot` — Create a new snapshot on a specified dataset

### Snapshot Operations via Local Commands

```bash
zfs snapshot tank/data@my-snapshot          # Create
zfs list -t snapshot -r tank/data           # List
zfs rollback tank/data@my-snapshot          # Rollback (destroys newer data)
zfs destroy tank/data@my-snapshot           # Delete
zfs diff tank/data@snap1 tank/data@snap2    # Compare
zfs send tank/data@snap1 | zfs receive backup/data  # Replicate
```

---

## Scrubs and Data Integrity

### What Scrubs Do

A ZFS scrub reads every data and metadata block in a pool, verifies each block's checksum against the stored checksum, and repairs any corruption using redundant copies (in mirrored or RAIDZ pools).

### Scrub Schedule

- Pools under 20TB: Weekly
- Pools 20-100TB: Every two weeks
- Pools over 100TB: Monthly (scrubs on very large pools can take days)

**Never disable scrubs.** Scrubs are the primary mechanism for detecting silent data corruption before it spreads beyond the pool's ability to repair.

### Scrub Behavior

- Scrubs run at low priority by default and yield to application I/O.
- On large pools, scrubs can take hours to days.
- Only one scrub can run per pool at a time.
- Scrub progress is reported via `zpool status`.
- If a scrub finds errors, ZFS repairs them from redundant copies and reports the repair count.

### Interpreting Scrub Results

```
scan: scrub repaired 0B in 04:32:15 with 0 errors on Sun Jan 14 06:32:15 2024
```

- **repaired 0B with 0 errors**: Healthy pool, all data verified intact.
- **repaired 4K with 0 errors**: ZFS found and fixed minor corruption. Investigate the affected disk.
- **0 errors but very long duration**: May indicate slow disks or heavy concurrent I/O.
- **errors > 0**: Unrepaired corruption detected. This is a data integrity emergency.

---

## SMART Monitoring

### Key SMART Attributes

| ID | Attribute | Threshold | Action |
|----|-----------|-----------|--------|
| 5 | Reallocated Sector Count | > 0 | Monitor closely; increasing values indicate disk failure |
| 9 | Power-On Hours | > 40,000 | Aging drive; plan replacement |
| 187 | Reported Uncorrectable Errors | > 0 | Investigate immediately |
| 188 | Command Timeout | > 0 | May indicate controller or cable issue |
| 194 | Temperature | > 45C (HDD), > 70C (SSD) | Improve cooling |
| 197 | Current Pending Sector Count | > 0 | Sectors awaiting reallocation; disk is developing problems |
| 198 | Offline Uncorrectable | > 0 | Sectors that failed offline testing |

### SMART Monitoring via MCP

- `get_disk_health` — Retrieve SMART data for all disks

### SMART Monitoring via Local Commands

```bash
smartctl -a /dev/sda                   # Full SMART report
smartctl -l error /dev/sda             # Error log
smartctl -l selftest /dev/sda          # Self-test history
smartctl -t short /dev/sda             # Start short self-test
smartctl -t long /dev/sda              # Start long self-test (can take hours)

midclt call disk.query                 # List all disks
midclt call smart.test.results '[1]'   # SMART test results for disk ID 1
```

---

## Share Types

### SMB (Server Message Block)

Used for Windows and macOS file sharing. Key considerations:
- Requires NFSv4 ACLs on the underlying dataset for proper Windows permission mapping
- Supports Active Directory integration for centralized authentication
- Case-insensitive by default (matches Windows behavior)
- Supports opportunistic locking (oplocks) for performance
- Shadow copies integration exposes ZFS snapshots as "Previous Versions" in Windows

### NFS (Network File System)

Used for Linux/Unix file sharing. Key considerations:
- NFSv4 strongly recommended over NFSv3 for security (Kerberos support)
- Uses POSIX ACLs by default, though NFSv4 ACLs are supported
- Case-sensitive
- Root squashing should be enabled to prevent remote root access
- Performance tuning: adjust rsize/wsize, number of NFS threads

### iSCSI

Block-level storage protocol. Key considerations:
- Uses zvols (ZFS volumes) rather than datasets
- Set `refreservation` equal to zvol size to prevent overcommit
- Supports CHAP authentication
- Use multipath for redundancy in production environments

### Share Configuration via MCP

- `list_smb_shares` — Enumerate all SMB shares with configuration
- `list_nfs_shares` — Enumerate all NFS exports with configuration

---

## Alert Management

### Alert Severity Levels

- **CRITICAL**: Requires immediate attention. Examples: pool degraded, disk failure, UPS on battery, unrecoverable data error.
- **WARNING**: Should be addressed within 24-48 hours. Examples: disk temperature high, pool approaching capacity, certificate expiring, update available.
- **NOTICE/INFO**: Informational. Examples: scrub completed successfully, snapshot task completed, replication finished.

### Alert Operations via MCP

- `get_alerts` — Retrieve all active alerts
- `dismiss_alert` — Dismiss an alert after it has been reviewed and addressed

### Common Alerts and Responses

| Alert | Severity | Response |
|-------|----------|----------|
| Pool is degraded | CRITICAL | Identify failed disk, replace immediately |
| SMART error on disk | WARNING | Run extended SMART test, plan replacement |
| Pool space > 80% | WARNING | Free space or expand pool |
| Scrub found errors | WARNING-CRITICAL | Investigate affected disks |
| UPS on battery | CRITICAL | Verify UPS health, check power source |
| Certificate expiring | WARNING | Renew certificate |
| Update available | INFO | Plan maintenance window for update |

---

## System Information

### System Data via MCP

- `get_system_info` — Retrieve TrueNAS version, hardware info, uptime, and resource utilization

### System Data via Local Commands

```bash
midclt call system.info                # System information
midclt call system.version             # TrueNAS version
midclt call system.host_id             # Host identifier
uptime                                 # System uptime and load
free -h                                # Memory utilization
top -bn1 | head -20                    # CPU and process summary
arc_summary                            # ZFS ARC cache statistics
```

---

## Critical Safety Rules

These rules must ALWAYS be followed when administering a TrueNAS system:

### Never Do These

1. **NEVER destroy a pool** (`zpool destroy`) without triple-confirming with the user and verifying backups exist. Pool destruction is instant and irreversible.
2. **NEVER destroy a dataset** (`zfs destroy -r`) without verifying there are no dependencies (shares, jails, VMs, replication tasks) and confirming backups.
3. **NEVER disable checksums** (`checksum=off`). ZFS checksums are the foundation of data integrity. Without them, silent corruption goes undetected.
4. **NEVER disable compression on existing data** and expect space savings. Compression is applied at write time; changing the property only affects new writes.
5. **NEVER enable deduplication** without verifying sufficient RAM (5GB per TB of deduplicated data) and understanding the performance impact. Deduplication cannot be easily disabled once enabled on existing data.
6. **NEVER force-import a pool** (`zpool import -f`) that is currently imported on another system. This causes catastrophic corruption in multi-host environments.
7. **NEVER resize a partition or disk** underlying a ZFS pool manually. Let ZFS manage its own disk layout.

### Always Do These

1. **ALWAYS snapshot before changes**: Before upgrading, migrating, deleting, or modifying datasets, create a snapshot for rollback capability.
2. **ALWAYS verify backups**: Before any destructive operation, confirm that backups are current and restorable.
3. **ALWAYS keep pools below 80% capacity**: ZFS performance degrades significantly above this threshold due to copy-on-write fragmentation.
4. **ALWAYS enable compression** (lz4 at minimum): The overhead is negligible, and the space and bandwidth savings are substantial.
5. **ALWAYS run regular scrubs**: Data integrity depends on periodic verification of all stored data.
6. **ALWAYS monitor disk health**: Configure SMART monitoring and email alerts for all disks.
7. **ALWAYS maintain redundancy**: Use at least RAIDZ1 (preferably RAIDZ2 for large disks) for any data that matters.
8. **ALWAYS use ECC RAM**: ZFS relies on data integrity in memory. Non-ECC RAM can silently corrupt data being written to disk. While ZFS will function on non-ECC RAM, it cannot protect against memory corruption.
9. **ALWAYS test restores**: A backup that cannot be restored is not a backup. Periodically test snapshot rollback and replication restore procedures.
10. **ALWAYS document your configuration**: Record pool topology, dataset hierarchy, share configurations, and backup schedules. This information is critical for disaster recovery.
