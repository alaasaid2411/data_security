# Data Security Web Application - Design Description

## Overview

This document describes the visual design and user experience of the Data Security Classwork 2 Flask application.

The application is a local web system for:

- user login
- user registration
- password reset
- admin/user role separation
- viewing users and credit card records
- demonstrating SQL Injection with a separate vulnerable page

The interface is kept simple and educational so the project is easy to explain during a class defense.

## General Visual Style

The app uses a dark modern dashboard style.

Main visual choices:

- dark blue/black gradient background
- centered login/register cards
- wider dashboard layout for admin tables
- blue primary buttons
- red danger buttons and SQL Injection warnings
- clear validation/error/success messages
- responsive layout for smaller screens

The design is stored in:

```text
src/styles/style1.css
```

## Page Descriptions

### 1. Landing Page

Route:

```text
/
```

Behavior:

- redirects automatically to `/login`

Purpose:

- keeps the login page as the main entry point.

### 2. Safe Login Page

Route:

```text
/login
```

Template:

```text
src/templates/login.html
```

Purpose:

- normal safe login for real users.

Main elements:

- username input
- password input
- login button
- forgot password link
- register link
- SQL Injection demo link
- flash messages
- validation or login error messages

Security behavior:

- this route uses safe parameterized database queries.
- SQL Injection input does not bypass the login here.

Success behavior:

- admin users are redirected to `/admin`
- normal users are redirected to `/user`

### 3. Register Page

Route:

```text
/register
```

Template:

```text
src/templates/register.html
```

Purpose:

- create a new standard user.
- collect credit card information for the new user.

Fields:

- username
- password
- first name
- last name
- Israeli ID
- credit card number
- valid date
- CVC

Validation:

- username must match the username regex.
- password must match the password regex.
- Israeli ID must be exactly 9 digits.
- credit card number must be 13-19 digits.
- valid date must be `MM/YY`.
- CVC must be exactly 3 digits.

Design notes:

- account fields and card fields are shown in one form.
- small helper text explains the required rules.
- error messages appear when validation fails.

### 4. Admin Dashboard

Route:

```text
/admin
```

Template:

```text
src/templates/admin.html
```

Access:

- admin users only.

Purpose:

- allow the admin to view all system data required by Classwork 2.

Visible sections:

- welcome/admin header
- flash messages
- optional SQL Injection demo warning when the session came from the vulnerable route
- users table
- credit cards table
- logout button

Users table columns:

- ID
- username
- role
- status

Credit cards table columns:

- ID
- user
- full name
- Israeli ID
- credit card number
- valid date
- CVC

Design notes:

- tables are horizontally scrollable.
- role values are shown with small pill styling.
- the dashboard uses a wider layout than login/register pages.

### 5. User Page

Route:

```text
/user
```

Template:

```text
src/templates/user.html
```

Access:

- standard users only.

Purpose:

- simple protected page for normal users.

Main elements:

- welcome message
- explanation that this is standard user access
- logout button

### 6. Forgot Password Page

Route:

```text
/forgot-password
```

Template:

```text
src/templates/forgot_pass.html
```

Purpose:

- start the password reset flow.

Main elements:

- username input
- continue button
- back to login link
- error message if the username does not exist

### 7. Reset Password Page

Route:

```text
/reset-password/<username>
```

Template:

```text
src/templates/reset_pass.html
```

Purpose:

- set a new password.

Main elements:

- warning/info box explaining that old passwords cannot be restored
- new password input
- validation message area
- save button
- back to login link

Validation:

- new password must follow the password regex.

### 8. Vulnerable Login Page

Route:

```text
/vulnerable-login
```

Template:

```text
src/templates/vulnerable_login.html
```

Purpose:

- intentionally demonstrate SQL Injection for Classwork 2.

Important:

- this page is intentionally vulnerable.
- it is separate from the normal safe login page.

Main elements:

- username input
- password input
- attack example box
- button to run vulnerable login
- executed SQL query display after failed attempts
- link back to safe login

Example attack input:

```text
' OR 1=1 --
```

Design notes:

- warning colors are used so it is clear this page is dangerous and educational.

### 9. SQL Injection Demo Result Page

Route:

```text
/sql-injection-demo
```

Template:

```text
src/templates/sql_injection_demo.html
```

Purpose:

- show the result of a successful SQL Injection attack.

Visible information:

- attacker input
- username and role gained by the attacker
- vulnerable SQL query that ran
- explanation of why the injection worked
- all users visible to the attacker
- all credit cards visible to the attacker

Design notes:

- red danger message highlights the successful attack.
- SQL query is displayed in a code-style box.
- tables reuse the admin dashboard style.

## Navigation Flow

Normal user flow:

```text
/ -> /login -> /user
```

Admin flow:

```text
/ -> /login -> /admin
```

Registration flow:

```text
/login -> /register -> /login
```

Password reset flow:

```text
/login -> /forgot-password -> /reset-password/<username> -> /login
```

SQL Injection demo flow:

```text
/login -> /vulnerable-login -> /sql-injection-demo
```

## Messages and Feedback

The UI includes several types of messages:

- success messages after login/register/reset
- error messages for invalid login or validation failure
- danger messages for SQL Injection demo success
- info boxes explaining page behavior

These messages make the application easier to understand while presenting the assignment.

## Form Design

Forms use:

- clear labels
- required inputs
- consistent spacing
- dark input backgrounds
- blue primary buttons
- red danger styling where needed

The register form uses a small grid layout for paired fields:

- first name / last name
- valid date / CVC

On small screens, the grid becomes one column.

## Table Design

The admin and SQL Injection result pages use tables for structured data.

Table behavior:

- full width inside dashboard sections
- horizontal scrolling if needed
- clear column headers
- subtle row borders
- role shown with pill styling

This keeps the database records easy to read during class presentation.

## Color Scheme

Main colors:

| Purpose | Color Style |
|---|---|
| Background | dark navy gradient |
| Cards/sections | dark transparent panels |
| Primary action | blue |
| Logout/danger | red |
| Success messages | green |
| Warning/demo info | yellow/red |
| Text | light gray/white |

## Responsive Design

The application supports smaller screens by:

- reducing card padding
- stacking form grid fields
- allowing dashboard tables to scroll horizontally
- keeping buttons and inputs full width where useful

## Security Presentation Notes

The UI intentionally separates the safe and unsafe behavior.

Safe behavior:

- `/login` is the correct login page.
- it uses prepared statements.
- injection input is treated as normal text.

Unsafe demo behavior:

- `/vulnerable-login` is intentionally unsafe.
- it uses raw SQL string concatenation.
- attack input can change the SQL command.
- the demo shows how an attacker can become admin and see private data.

This separation helps explain both sides of the assignment:

- how secure code should work
- how SQL Injection breaks insecure code

## Test Credentials

Admin account:

```text
username: admin
password: admin123
```

Standard user account:

```text
username: alaa
password: user123
```

SQL Injection demo input:

```text
' OR 1=1 --
```

## Summary

The design supports the Classwork 2 goals by showing:

- safe authentication
- role-based access
- SQLite data stored in readable tables
- admin visibility over users and credit cards
- regex validation feedback
- an intentional SQL Injection attack demonstration

The interface is simple, readable, and focused on explaining the data security concepts clearly.
