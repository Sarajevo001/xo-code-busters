# Admin Express server

Independent administrator service, default 127.0.0.1:3001. ADMIN_HOST and ADMIN_PORT are configured by the deployment environment.

GET /api/health and the explicitly permitted mock resources in ../public are available. Other paths return HTTP 503. Real administrator authentication, authorization, sessions, DB and management APIs are not implemented. Mock publication over HTTPS has been approved; do not use it as a real management interface.

Install dependencies with npm ci. Use the common deployment entry point and the administrator systemd unit for VPS deployment; explicit deployment approval and verification are required.
