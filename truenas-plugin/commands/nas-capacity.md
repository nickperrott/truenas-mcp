---
description: Analyze storage capacity across all pools and datasets — identify top consumers, growth trends, and space pressure
---

# Storage Capacity Analysis

Perform a detailed storage capacity analysis across all pools and datasets to understand space utilization and identify potential issues before they become critical.

## Step 1: Pool-Level Overview

Call `list_pools` to gather pool-level capacity data. For each pool, present:

| Pool | Size | Allocated | Free | Fragmentation | Capacity % |
|------|------|-----------|------|---------------|------------|
| tank | 20T  | 14T       | 6T   | 12%           | 70%        |

Flag pools based on capacity thresholds:
- **Green (< 70%)**: Healthy free space
- **Yellow (70-80%)**: Plan for expansion or cleanup
- **Red (80-90%)**: Urgent — ZFS performance degrades significantly above 80%
- **Critical (> 90%)**: Immediate action required — risk of writes failing

Note that ZFS best practice is to keep pools below 80% capacity. Above this threshold, the copy-on-write mechanism has difficulty finding contiguous free blocks, leading to fragmentation and significant performance degradation.

## Step 2: Dataset-Level Breakdown

Call `list_datasets` to enumerate all datasets and their space usage. For each dataset, collect:

- **Used**: Total space consumed including children and snapshots
- **Available**: Remaining space accessible to this dataset
- **Referenced**: Space used by the dataset's own data (excluding children)
- **Quota**: Any quota configured on the dataset
- **Reservation**: Any reservation guaranteeing minimum space
- **Compression ratio**: How effectively compression is reducing storage consumption

## Step 3: Top Consumers

Sort datasets by referenced space and present the top 10 largest consumers:

1. `tank/media/movies` — 4.2T (referenced), compression 1.05x
2. `tank/backups/server1` — 2.8T (referenced), compression 2.31x
3. `tank/documents` — 1.1T (referenced), compression 1.82x

For datasets with low compression ratios on compressible data types (documents, logs, databases), recommend enabling or changing compression algorithms (lz4 for general use, zstd for higher ratios).

## Step 4: Snapshot Space Analysis

Identify datasets where snapshots consume significant space:

| Dataset | Data Size | Snapshot Size | Snapshot % of Total |
|---------|-----------|---------------|---------------------|
| tank/vms | 500G | 280G | 36% |

Datasets where snapshot space exceeds 25% of total usage warrant review of retention policies or investigation of high data churn.

## Step 5: Quota and Reservation Review

List any datasets with quotas or reservations configured:

- Datasets approaching their quota limit (> 85% used)
- Over-provisioned reservations (reservation significantly larger than actual usage)
- Child datasets that might be consuming parent quota unexpectedly

## Step 6: Capacity Projections

If historical data is available, estimate:

- Days until the pool reaches 80% capacity at the current growth rate
- Datasets with the fastest growth rates
- Recommended timeline for capacity expansion

## Step 7: Recommendations

Provide actionable recommendations:

- Datasets where enabling or changing compression would recover space
- Stale snapshots that could be pruned
- Datasets that would benefit from quotas to prevent runaway growth
- Pools that need capacity expansion planning
- Consider deduplication only for specific workloads (VDI, backup) — note the significant memory overhead (5GB RAM per TB of deduplicated data)

## Local Commands

When running directly on TrueNAS, these commands provide raw capacity data:

```bash
# Detailed pool capacity
zpool list -v

# All datasets sorted by used space
zfs list -o name,used,avail,refer,compressratio,quota,reservation -s used -r tank

# Snapshot space per dataset
zfs list -t snapshot -o name,used,refer -s used

# Fragmentation details
zpool get fragmentation tank

# Dataset growth over time via midclt
midclt call pool.dataset.query '[]' '{"select":["name","used","available"],"order_by":["-used.parsed"]}'
```
