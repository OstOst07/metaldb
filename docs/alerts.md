# Failure Alerts

## Purpose
Alerts are used to notify the administrator when the application has problems.

## Alert Conditions

An alert should be triggered when:

- The health endpoint does not return status `healthy`.
- The application returns repeated HTTP 500 errors.
- The database connection fails.
- The application container stops.
- Response time becomes unusually high.
- Login failures occur repeatedly.

## Severity Levels

### Warning
- Slow response time
- Repeated failed login attempts
- Temporary health check failure

### Critical
- Application is unavailable
- Database connection fails
- Docker container stops
- Repeated server errors

## Response

When an alert is triggered:

1. Check Docker logs.
2. Check application logs.
3. Check the health endpoint.
4. Restart the affected service if necessary.
5. Investigate the cause.
6. Document the incident.

## Commands

Check container status:

```bash
docker compose ps