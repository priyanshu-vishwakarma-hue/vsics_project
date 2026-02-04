# Test Account Credentials

## ✅ All Accounts Working

All test accounts have been verified and are working correctly. Use these credentials to log in:

## Login Credentials

| Role        | Username    | Password    | Dashboard URL                          |
|-------------|-------------|-------------|----------------------------------------|
| Admin       | admin       | Admin123!   | /dashboards/admin.html                 |
| Coordinator | coordinator | Coord123!   | /dashboards/coordinator.html           |
| Volunteer   | volunteer   | Volun123!   | /dashboards/volunteer.html             |
| Participant | participant | Parti123!   | /dashboards/participant.html           |

## How to Login

1. Navigate to: http://127.0.0.1:5000/login.html
2. Enter the username and password from the table above
3. Click "Login"
4. You will be automatically redirected to the appropriate dashboard

## Important Notes

⚠️ **Password Case Sensitivity**: Passwords are case-sensitive. Make sure to enter them exactly as shown:
- Admin123! (capital A, capital A in Admin)
- Coord123! (capital C)
- Volun123! (capital V)
- Parti123! (capital P)

⚠️ **Common Issues**:
- If you get "Invalid credentials", double-check the password case
- Make sure there are no extra spaces before or after the username/password
- The exclamation mark (!) is part of the password

## Testing Different Roles

Each role has different permissions and dashboard views:

- **Admin**: Full system access, can manage all users and events
- **Coordinator**: Can create and manage events
- **Volunteer**: Can view assigned tasks and mark attendance
- **Participant**: Can register for events and view their participation

## Resetting Accounts

If you need to reset all accounts (e.g., if passwords get changed), run:

```bash
cd backend
python scripts/reset_users.py
```

This will delete all existing users and recreate them with the default passwords listed above.

## Security Warning

⚠️ These are test accounts with weak passwords for development purposes only.
**DO NOT use these credentials in production!**

Before deploying to production:
1. Delete all test accounts
2. Create proper admin accounts with strong passwords
3. Implement proper user registration and password policies
