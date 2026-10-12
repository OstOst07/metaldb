# Secrets Usage and Rotation

## Secrets Used
The application stores sensitive values in environment variables (.env).

Examples:
- SECRET_KEY
- DB_NAME
- DB_USER
- DB_PASSWORD
- DB_HOST
- DB_PORT

The `.env` file is not committed to Git and is listed in `.gitignore`.

## Rotation

Secrets should be rotated:
- If they are exposed or suspected to be compromised.
- Before deploying to production.
- On a regular schedule (for example every 90 days).

When rotating a secret:
1. Generate a new secret.
2. Update the `.env` file or secret manager.
3. Restart the application.
4. Verify that the application works correctly.
5. Remove the old secret.