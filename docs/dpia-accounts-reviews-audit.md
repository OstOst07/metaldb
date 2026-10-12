# Data Protection Impact Assessment (DPIA)

## 1. Description of the Processing
The system processes user account data, user reviews, and audit log data for a music database application focused on metal artists and albums.
- Accounts: Used to identify users
- Reviews: Used to allow users to rate and review content
- Audit data: Used to track important system actions

## 2. Types of Personal Data
- Username
- Email address
- Password (stored as a hashed value)
- Review content linked to a user
- Audit logs containing user ID, action, and timestamp

## 3. Purpose of Processing
- Allow users to create and manage accounts
- Allow users to submit reviews
- Maintain system security and traceability through audit logs

## 4. Lawful Basis
The processing is necessary for the functionality of the application and user interaction.

## 5. Risks to Data Subjects
- Unauthorized access to user accounts
- Exposure of personal data
- Misuse of audit log information

## 6. Risk Mitigation Measures
- Passwords are stored as hashed values
- Access to sensitive data is restricted
- Audit logs are not publicly accessible
- Basic access control is implemented

## 7. Conclusion
The risks are considered low due to the limited scope of the system and the applied security measures.