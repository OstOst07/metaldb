# MetalDB 🤘

## Mål
Mini MetalDB er et full-stack webprosjekt med fokus på **sikkerhet, struktur og personvern**.  
Målet er å bygge en trygg plattform for musikkinteresserte, med særlig vekt på god praksis for datahåndtering.

---

## Teknologi
Prosjektet benytter følgende teknologier:

- **Python**
- **Django**
- **PostgreSQL**
- **Docker**
- **Pytest**
- **Git**
   

---

## Status
🚧 **Sprint 1 – Under utvikling**

During this sprint, the project has focused on:
- Repository structure and setup
- Documentation and scope definition
- GDPR, DPIA, and risk assessment
- Laying the groundwork for future development

---

## Accessing the dev server from other devices (LAN / phone)

Quick steps to let a colleague or your phone reach your local Django dev server:

1. Find your PC's local IP (PowerShell):
```powershell
ipconfig
```
Look for the IPv4 address on your Wi‑Fi adapter (e.g. `192.168.1.42`).

2. Run the Django dev server listening on all interfaces:
```bash
python manage.py runserver 0.0.0.0:8000
```

3. Open the site from another device on the same network:
```
http://192.168.1.42:8000
```

Notes:
- The project sets `ALLOWED_HOSTS=['*']` when `DEBUG=True` to simplify local testing. Do not use `DEBUG=True` or `ALLOWED_HOSTS=['*']` in production.
- If the other device still cannot connect, allow `python.exe` or TCP port `8000` through Windows Firewall.

Optional: temporary public sharing with `ngrok` (good for quick demos):
1. Install ngrok and run it pointing to your dev port:
```bash
ngrok http 8000
```
2. Share the HTTPS forwarding URL ngrok gives you.

Security: avoid exposing a DEBUG-enabled dev server to the public long-term.
