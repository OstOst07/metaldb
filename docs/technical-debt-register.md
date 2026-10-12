# Technical Debt Register

This document tracks known technical debt identified during Sprint 1 and Sprint 2 of the Mini MetalDB project.

---

## TD-01: Incomplete Authentication and Authorization

- **Description:** Authentication and authorization are not fully implemented.
- **Reason:** Focus was on setting up project structure and core functionality.
- **Impact:** Limited access control and security enforcement.
- **Priority:** High
- **Planned Resolution:** Implement Django authentication and role-based access control in a future sprint.
- **Status:** Open

---

## TD-02: Limited Error Handling

- **Description:** Error handling is minimal and not standardized across the application.
- **Reason:** Early development phase and time constraints.
- **Impact:** Poor user experience and harder debugging.
- **Priority:** Medium
- **Planned Resolution:** Introduce centralized error handling and logging.
- **Status:** Open

---

## TD-03: Missing Automated Tests

- **Description:** Automated unit and integration tests are not yet implemented.
- **Reason:** Priority was given to feature development.
- **Impact:** Increased risk of regressions.
- **Priority:** Medium
- **Planned Resolution:** Add test coverage using Django test framework.
- **Status:** Open

---

## TD-04: Simplified Docker Configuration

- **Description:** Docker setup is minimal and not optimized for production.
- **Reason:** Docker was introduced primarily for development consistency.
- **Impact:** Not suitable for production deployment.
- **Priority:** Low
- **Planned Resolution:** Improve Docker configuration and environment separation.
- **Status:** Open