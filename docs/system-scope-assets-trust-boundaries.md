# System Scope, Assets, and Trust Boundaries

## 1. System Scope

The system is a web-based music database application focused on metal artists, albums, and tracks.

### In Scope
- Web frontend used by users
- Backend API handling business logic
- Database storing music data, user accounts, reviews, and audit logs
- User authentication and authorization
- Review creation and management

### Out of Scope
- Payment systems
- Mobile applications
- External third-party integrations
- Advanced analytics and recommendation systems

## 2. System Assets

The following assets are considered important and must be protected:

### Data Assets
- User account data (username, email, hashed passwords)
- User-generated reviews
- Audit logs
- Music metadata (artists, albums, tracks)

### Technical Assets
- Backend application code
- Database
- Server configuration
- Authentication mechanisms

## 3. Trust Boundaries

Trust boundaries define where data crosses from one trust level to another.

### User to Frontend
- Boundary between end users and the web application
- Untrusted input enters the system

### Frontend to Backend
- Boundary where requests are sent from the client to the API
- Requires validation and authentication

### Backend to Database
- Boundary between application logic and data storage
- Access restricted to backend services only

### Admin Access
- Boundary between regular users and administrators
- Elevated privileges require additional access control

## 4. Conclusion

Clear definition of system scope, assets, and trust boundaries helps identify security risks and ensures that sensitive data is properly protected.