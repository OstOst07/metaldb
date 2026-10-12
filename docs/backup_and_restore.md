# Backup and Restore Guide

## Purpose

This document describes how to back up and restore the MetalDB PostgreSQL database.

---

# Create a Backup

Run:

```bash
docker compose exec db pg_dump -U postgres metaldb > backup.sql
```

This creates a file called `backup.sql` containing the database.

---

# Restore a Backup

Run:

```bash
docker compose exec -T db psql -U postgres metaldb < backup.sql
```

This restores the database from the backup.

---

# Verify the Restore

After restoring:

1. Start the application.
2. Open the application in the browser.
3. Verify that:
   - Users exist.
   - Bands are present.
   - People are present.
   - Albums and tracks are available.
   - Reviews are visible.

---

# Backup Frequency

Recommended schedule:

- Before every deployment.
- Before database migrations.
- Weekly scheduled backups.
- Before major application updates.

---

# Backup Storage

Backups should be stored:

- On secure storage.
- With restricted access.
- Separate from the application server.

---

# Recovery Procedure

If data is lost:

1. Stop the application.
2. Restore the latest backup.
3. Start the application.
4. Verify that all data has been restored.
5. Perform smoke tests.