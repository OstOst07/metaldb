# Data Protection Impact Assessment (DPIA)

# Data Protection Impact Assessment (DPIA)

## 1. Project Overview
This project is a music database application focused on metal artists, albums, and tracks.  
The system allows users to create accounts, submit reviews, and interact with publicly available music data.

## 2. Description of Data Processing
The system processes personal data related to user accounts, user-generated reviews, and audit logs.

- Account data is used for authentication and user identification.
- Review data is used to allow users to rate and review content.
- Audit data is used to monitor system activity and maintain security.

## 3. Types of Personal Data
The following personal data is processed:
- Username
- Email address
- Password (stored as a hashed value)
- Reviews linked to a user account
- Audit logs containing user ID, action, and timestamp

## 4. Purpose of Processing
Personal data is processed for the following purposes:
- User authentication and account management
- Allowing users to submit and manage reviews
- Ensuring system security and traceability through audit logs

## 5. Lawful Basis for Processing
The processing of personal data is necessary for the functionality of the application and to provide core features to users.

## 6. Risk Assessment

### Risk 1: Unauthorized Access to Personal Data
- Impact: Exposure of user information
- Likelihood: Low

### Risk 2: Data Leakage
- Impact: Loss of privacy and user trust
- Likelihood: Low

### Risk 3: Misuse of Audit Logs
- Impact: Privacy concerns
- Likelihood: Very low

## 7. Mitigation Measures
The following measures are implemented to reduce risks:
- Role-based access control (RBAC)
- Passwords are stored as hashed values
- Personal data is not publicly accessible
- Audit logs are restricted to authorized users only
- Limited access to system logs and database

## 8. Conclusion
Based on the limited scope of the system and the implemented security measures, the overall risk to data subjects is considered low.  
No additional mitigation measures are required at this stage.
