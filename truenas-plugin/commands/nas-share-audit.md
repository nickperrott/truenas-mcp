---
description: Audit all SMB and NFS shares for permission issues, security misconfigurations, and best practice compliance
---

# Share Audit

Perform a comprehensive audit of all configured SMB (Windows/Samba) and NFS (Unix/Linux) shares to identify permission issues, security risks, and configuration best practices.

## Step 1: Enumerate SMB Shares

Call `list_smb_shares` to retrieve all SMB share configurations. For each share, examine:

- **Share name** and **path**: The exported name and underlying filesystem path
- **Enabled status**: Whether the share is currently active
- **Guest access**: Whether anonymous/guest access is permitted (security risk)
- **Access-based share enumeration (ABE)**: Whether users only see shares they can access
- **Read-only vs read-write**: The default access mode
- **Hosts allow/deny**: Any IP-based access restrictions
- **Recycle bin**: Whether a shadow recycle bin is enabled
- **Audit logging**: Whether access is being logged
- **Purpose preset**: Home share, default, time machine, etc.

### SMB Security Checks

Flag these security concerns:

1. **Guest access enabled**: Shares allowing unauthenticated access should be reviewed. This is rarely appropriate outside isolated lab environments.
2. **World-writable paths**: Shares pointing to datasets with overly permissive POSIX or NFSv4 ACL permissions.
3. **No hosts allow restriction**: Shares accessible from any network address when they should be restricted.
4. **Missing audit logging**: Shares containing sensitive data without access logging enabled.
5. **SMB1 protocol**: If SMB1 (deprecated, insecure) is still enabled at the service level.

## Step 2: Enumerate NFS Shares

Call `list_nfs_shares` to retrieve all NFS export configurations. For each export, examine:

- **Path**: The exported filesystem path
- **Authorized networks/hosts**: Which clients can mount the export
- **Read-only vs read-write**: The access mode
- **Maproot/mapall user**: How remote root and user permissions are mapped
- **Security mode**: sys (weakest), krb5, krb5i, or krb5p (strongest)
- **Enabled status**: Whether the export is currently active

### NFS Security Checks

Flag these security concerns:

1. **No network restriction**: NFS exports available to all hosts (`*` or empty authorized networks) should always be restricted to specific subnets.
2. **Root squashing disabled**: When maproot is set to root, remote root users have full root access to the exported filesystem. This is dangerous outside trusted environments.
3. **Using sec=sys**: The weakest NFS security mode relies only on UID/GID matching with no cryptographic authentication. Recommend Kerberos (krb5/krb5i/krb5p) for sensitive data.
4. **Wide subnet masks**: Exports authorized for large subnets (e.g., /8 or /16) when a narrower scope would suffice.
5. **NFS version**: Note if NFSv3 is in use (lacks strong security features compared to NFSv4).

## Step 3: Cross-Reference with Datasets

Call `list_datasets` to cross-reference share paths with dataset properties:

- Verify that shared datasets have appropriate ACL types configured (POSIX for NFS, NFSv4 for SMB, or a compatible mode)
- Check that compression is enabled on shared datasets
- Verify atime is disabled on shared datasets (reduces unnecessary writes)
- Confirm case sensitivity settings match the share protocol (case-insensitive for SMB interoperability)

## Step 4: Overlap Detection

Identify shares that overlap or conflict:

- Multiple SMB shares pointing to the same dataset or overlapping paths
- SMB and NFS shares exporting the same dataset (ACL type conflicts are common)
- Nested shares where a parent and child dataset are both shared

When SMB and NFS share the same dataset, flag the ACL compatibility concern: SMB expects NFSv4 ACLs while NFS traditionally uses POSIX permissions. Mixing protocols on the same dataset leads to permission confusion.

## Step 5: Generate Audit Report

Compile findings into a structured report:

### Share Inventory
Summary table of all shares with protocol, path, access mode, and status.

### Security Findings
Numbered list of findings ordered by severity (CRITICAL, WARNING, INFO).

### Recommendations
Specific remediation steps for each finding:
- Disable guest access on share X
- Add network restriction to NFS export Y
- Enable audit logging on share Z
- Consider splitting dataset A into separate SMB and NFS datasets

## Local Commands

When running directly on TrueNAS:

```bash
# Detailed SMB configuration
midclt call sharing.smb.query

# NFS exports
midclt call sharing.nfs.query

# Current SMB connections
smbstatus --shares

# Current NFS clients
showmount -a

# Check effective ACLs on a path
getfacl /mnt/tank/sharepath

# Verify SMB service configuration
midclt call smb.config
```
