# Staging: Besucher ohne Anmeldung auf die Live-Seite weiterleiten

Status: **offen** – Wunsch von Eva vom 01.12.2026, umzusetzen auf dem Server (nginx, Ralf).

## Ziel

Wer https://staging.egroupware.org aufruft und nicht angemeldet ist, landet automatisch auf
https://www.egroupware.org/de/. Das Team kann staging weiter mit dem bisherigen Passwort nutzen.

## Warum nicht einfach „ohne Anmeldung weiterleiten“?

Der Passwortschutz ist Basic Auth (`401`, `Basic realm="Restricted"`). Das Anmeldefenster zeigt der
Browser nur, wenn der Server mit `401` antwortet. Leitet der Server jeden ohne Anmeldung sofort weiter,
kommt auch das Team nie mehr an das Anmeldefenster.

Lösung: eine eigene Anmeldeadresse fürs Team. Sie zeigt das Passwortfenster und setzt danach ein
Cookie, damit dieser Browser nicht mehr weitergeleitet wird. Der Passwortschutz bleibt für alle Seiten
bestehen – das Cookie entscheidet nur, ob statt der Weiterleitung das Anmeldefenster kommt.

## Ablauf

- Normale Besucher → `302` auf https://www.egroupware.org/de/
- Team → einmal https://staging.egroupware.org/anmelden aufrufen, Passwort eingeben, danach
  staging wie gewohnt nutzen (Cookie 30 Tage gültig)

## Vorschlag nginx (im `server`-Block von staging.egroupware.org)

```nginx
# Team-Anmeldung: zeigt das Passwortfenster und merkt sich per Cookie,
# dass dieser Browser zum Team gehoert
location = /anmelden {
    auth_basic           "Restricted";
    auth_basic_user_file /etc/nginx/.htpasswd-staging;   # vorhandene Datei eintragen
    add_header Set-Cookie "staging_team=1; Path=/; Max-Age=2592000; Secure; HttpOnly; SameSite=Lax";
    return 302 /de/;
}

location / {
    # Weder angemeldet noch Team-Cookie: auf die Live-Seite schicken
    set $to_live 1;
    if ($http_authorization) { set $to_live 0; }
    if ($cookie_staging_team = "1") { set $to_live 0; }
    if ($to_live) { return 302 https://www.egroupware.org/de/; }

    auth_basic           "Restricted";
    auth_basic_user_file /etc/nginx/.htpasswd-staging;
    # ... bisherige Einstellungen ...
}
```

## Bitte prüfen

- **Deploy-Hooks:** Die GitHub-Workflows rufen `https://staging.egroupware.org/hooks/deploy-staging`
  und `/hooks/deploy-egroupware-org` auf. Diese Adressen dürfen nicht weitergeleitet werden
  (eigener `location`-Block vor `location /`).
- **Ziel:** `302` (vorübergehend) auf die deutsche Startseite. Alternative: auf
  https://www.egroupware.org/ weiterleiten, dann greift die Sprachweiche (DE/EN).
- Den Pfad zur vorhandenen Passwortdatei eintragen; keine Zugangsdaten in dieses Repository.
