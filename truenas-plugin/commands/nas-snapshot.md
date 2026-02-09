---
description: Manage ZFS snapshots for a dataset — list existing snapshots, create new ones, and review retention
---

# Snapshot Management

Manage ZFS snapshots for a specific dataset. Accepts the dataset name as `$ARGUMENTS`.

If `$ARGUMENTS` is empty, ask the user which dataset they want to manage. You can call `list_datasets` to show available datasets and let them choose.

## Step 1: Identify the Target Dataset

Parse `$ARGUMENTS` to determine the target dataset. The argument should be a fully qualified dataset path such as `tank/documents` or `mainpool/media/photos`.

Validate the dataset exists by calling `list_datasets` and checking for an exact match. If no match is found, suggest datasets with similar names.

## Step 2: List Existing Snapshots

Call `list_snapshots` with the target dataset to retrieve all current snapshots. Display them in a table with:

| Snapshot Name | Creation Date | Size (Used) | Size (Referenced) |
|---|---|---|---|
| tank/documents@auto-2024-01-15 | 2024-01-15 02:00 | 128K | 50G |

Sort by creation date, newest first. Note:

- **Used**: Space uniquely held by this snapshot (would be freed if destroyed)
- **Referenced**: Total data accessible from this snapshot

Calculate the total space consumed by all snapshots for this dataset.

## Step 3: Snapshot Analysis

Provide analysis of the snapshot state:

- **Retention pattern**: Are snapshots following a regular schedule (hourly, daily, weekly)?
- **Growth trend**: Is the used space per snapshot increasing, suggesting higher data churn?
- **Oldest snapshot**: Flag if snapshots older than 90 days exist, as they may hold significant space
- **Gap detection**: Identify any periods where expected snapshots are missing

## Step 4: Create a New Snapshot (if requested)

If the user wants to create a new snapshot, call `create_snapshot` with:

- **dataset**: The fully qualified dataset path
- **name**: A descriptive name following the convention `manual-YYYY-MM-DD-HHMMSS` using the current timestamp

Before creating, confirm with the user:
> Creating snapshot `tank/documents@manual-2024-01-15-143022`. Proceed?

After creation, call `list_snapshots` again to verify the new snapshot appears.

## Step 5: Recommendations

Based on the analysis, provide recommendations:

- If no automated snapshots exist, suggest configuring periodic snapshot tasks
- If snapshot space exceeds 20% of the dataset's used space, suggest reviewing retention policies
- If there are more than 100 snapshots, warn about potential performance impact on listing and replication
- Recommend keeping at least one recent snapshot before making destructive changes

## Local Commands

When running on TrueNAS directly, these local commands provide additional snapshot capabilities:

```bash
# List snapshots with detailed properties
zfs list -t snapshot -r tank/documents -o name,creation,used,referenced,compressratio

# Create a snapshot with a custom name
zfs snapshot tank/documents@my-snapshot

# Compare two snapshots to see what changed
zfs diff tank/documents@snap1 tank/documents@snap2

# Check snapshot holds (prevents deletion)
zfs holds tank/documents@my-snapshot

# View snapshot via midclt
midclt call zfs.snapshot.query '[["dataset","=","tank/documents"]]' '{"order_by":["name"]}'
```
