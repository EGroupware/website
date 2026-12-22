# Weiterleitungen (301) für den Webserver

Sammelliste für Ralf: Adressen, die es nicht mehr gibt oder die umgezogen sind. Sie sollen auf
dem Server dauerhaft (HTTP 301) auf die neue Adresse zeigen. Solange das nicht eingerichtet ist,
liegt bei einigen eine kleine HTML-Datei mit Meta-Refresh unter der alten Adresse (Spalte
„Übergang“). Die kann entfernt werden, sobald die 301 auf dem Server aktiv ist.

**Pflege:** Wer eine Seite löscht oder umbenennt, trägt sie hier ein (siehe `.claude/CLAUDE.md`).
Status: *offen* → *eingerichtet am …* (dann kann die HTML-Weiterleitung weg).

Alle Adressen ohne `.html`, relativ zu `https://www.egroupware.org`.

## Eingerichtet am 22.12.2026 (vorher alle live 404, danach live geprüft)

- **Umbenennungen vom 04.12.2026** (Tabelle „Seiten umbenannt“): `/de/caldav-synchronisierer`,
  `/en/caldav-synchronizer`, `/de/community-edition-vs-epl`, `/en/community-edition-vs-epl`.
- **Neu 22.12.2026:** `/de/egroupware-ce-vs-epl`, `/en/egroupware-ce-vs-epl` → `…/community-edition-vs-pro`;
  `/applications`, `/en/applications`, `/de/applications`, `/de/anwendungen` → `/en/features` bzw. `/de/funktionen`;
  Einzahl `/application`, `/en/application` → `/en/features`, `/de/application` → `/de/funktionen`.
- **Weiterleitungskette kaputt:** `/EPL`, `/epl` und `/products` (eingerichtet 19.11.2026) zeigen
  auf `/de/community-edition-vs-epl` – das ist seit der Umbenennung 404. Bitte direkt auf
  `/de/community-edition-vs-pro` umstellen.
- **Seiten zusammengelegt (19.11.2026):** `/fr/instance-non-trouvee`, `/es/instancia-no-encontrada`
  → `/en/noinstancefound`, sowie das Muster `/fr/*`, `/es/*`, `/it/*` → `/en/` (z. B. `/fr/` ist 404).
- Dazu der Schrägstrich-Punkt direkt darunter (`/thank-you/`).

**Abgleich mit dem Server (22.12.2026, nur gelesen, nichts geändert):** `weiterleitungen.conf` ist
zuletzt am 19.11.2026 geändert; alles danach fehlt. In `wp-config-redirects.conf` zeigen `/EPL`,
`/epl`, `/products` noch auf `/de/community-edition-vs-epl`. Für `/fr/*`, `/es/*`, `/it/*` und die
beiden „Instanz nicht gefunden“-Seiten gibt es keine Regel. Alle Ziele unten existieren im Repo.

So eingespielt am 22.12.2026 (Sicherungen: `*.bak-20261222-redirects` in `/etc/nginx/snippets/`; `nginx -t` ok, reload, alle Adressen und Bestandsseiten live geprüft):

```nginx
# --- weiterleitungen.conf: ergaenzen ---
# Seiten umbenannt (04.12.2026)
location = /de/caldav-synchronisierer   { return 301 /de/erweiterungen; }
location = /en/caldav-synchronizer      { return 301 /en/extensions; }
location = /de/community-edition-vs-epl { return 301 /de/community-edition-vs-pro; }
location = /en/community-edition-vs-epl { return 301 /en/community-edition-vs-pro; }
# Alte WordPress-Adressen (22.12.2026)
location = /de/egroupware-ce-vs-epl     { return 301 /de/community-edition-vs-pro; }
location = /en/egroupware-ce-vs-epl     { return 301 /en/community-edition-vs-pro; }
location = /de/applications             { return 301 /de/funktionen; }
location = /de/anwendungen              { return 301 /de/funktionen; }
location = /de/application              { return 301 /de/funktionen; }
location = /en/applications             { return 301 /en/features; }
location = /en/application              { return 301 /en/features; }
location = /application                 { return 301 /en/features; }
location = /applications {
        add_header Vary "Accept-Language" always;
        include /etc/nginx/snippets/egw-website-headers.conf;   # wie bei "location = /"
        if ($lang_prefix = de) { return 302 /de/funktionen; }
        return 302 /en/features;
}
# Fruehere WPML-Sprachen (19.11.2026); Einzelregeln haben als exakte Treffer Vorrang
location = /fr/instance-non-trouvee     { return 301 /en/noinstancefound; }
location = /es/instancia-no-encontrada  { return 301 /en/noinstancefound; }
location ~ ^/(fr|es|it)(/.*)?$          { return 301 /en/; }

# --- wp-config-redirects.conf: Ziel direkt auf die neue Seite (Kette vermeiden) ---
location = /EPL      { return 301 /de/community-edition-vs-pro; }
location = /epl      { return 301 /de/community-edition-vs-pro; }
location = /products { return 301 /de/community-edition-vs-pro; }

# --- wp-migration-fixes.conf: Schraegstrich-Regel um Sprachwahl erweitern ---
# (/thank-you/ von Digistore24 und alle anderen alten Adressen ohne Sprachkuerzel)
location ~ ^(?<trimmed>/.+)/$ {
        if (-f $document_root$trimmed.html)              { return 301 $trimmed; }
        if (-f $document_root/$lang_prefix$trimmed.html) { return 302 /$lang_prefix$trimmed; }
        if (-f $document_root/de$trimmed.html)           { return 302 /de$trimmed; }
        if (-f $document_root/en$trimmed.html)           { return 302 /en$trimmed; }
        try_files $uri $uri.html $uri/ =404;
}
```

Hinweis zur letzten Regel: Bei den 302-Zielen fehlt `Vary: Accept-Language` (ein `add_header` im
`if` würde die Kopfzeilen aus `egw-website-headers.conf` für diese Antwort ersetzen). Wenn das
stört, stattdessen nur `return 302 $trimmed;` setzen, sobald `/de$trimmed.html` oder
`/en$trimmed.html` existiert – dann übernimmt `@lang` die Sprachwahl im zweiten Schritt.

## Eingerichtet (22.12.2026): Adressen ohne Sprachkürzel mit Schrägstrich am Ende

**Anlass:** Die Dankeseite nach einer Bestellung über Digistore24 meldet 404. Dort ist
vermutlich noch die alte WordPress-Adresse `/thank-you/` (mit Schrägstrich) eingetragen.

**Geprüft 22.12.2026:**

| Adresse | Ergebnis |
|---|---|
| `/thank-you` | 302 auf `/en/thank-you` bzw. `/de/thank-you` (Sprachregel, siehe unten) |
| `/thank-you/` | **404** |
| `/thank-you/?order_id=…` | **404** |
| `/de/thank-you/`, `/en/thank-you/` | 301 auf die Adresse ohne Schrägstrich, funktioniert |

Die Schrägstrich-Regel greift nur, wenn es die Datei ohne Schrägstrich gibt; im Hauptordner gibt es
keine `thank-you.html`. Die Sprachregel (`@lang`) wird für `/thank-you/` nicht erreicht.

**Wunsch:** Die Sprachregel auch für Adressen mit Schrägstrich am Ende anwenden, also
`/xyz/` → wie `/xyz` behandeln (302 auf `/de/xyz` bzw. `/en/xyz` nach Browsersprache), sofern es
kein echter Ordner ist. Damit funktionieren alle alten WordPress-Adressen ohne Sprachkürzel, nicht
nur `/thank-you/`. Mindestens aber: `/thank-you/` → `/en/thank-you` (bzw. nach Browsersprache).
Query-Parameter von Digistore24 werden auf der Dankeseite nicht ausgewertet und dürfen wegfallen.

Zusätzlich wird in Digistore24 die Dankeseite direkt auf `/de/thank-you` bzw. `/en/thank-you`
umgestellt.

Status: offen

## Eingerichtet (25.11.2026): Adressen ohne Sprachkürzel nach Browsersprache weiterleiten

**Wunsch Birgit:** Auf der alten WordPress-Seite ging z. B. `www.egroupware.org/status` ohne `de/`
oder `en/` und landete auf der Statusseite. Auf der neuen Seite gibt das 404 (geprüft 25.11.2026).
Das soll **allgemein per Regel** funktionieren, nicht Seite für Seite.

**Regel:** Gibt es eine Adresse `/xyz` nicht, aber `de/xyz.html` und/oder `en/xyz.html`, dann
weiterleiten auf die passende Sprache, gewählt nach `Accept-Language`, genau wie bei der Startseite
(`/` → `/de/` bzw. `/en/` funktioniert bereits). Gibt es die Seite nur in einer Sprache, dorthin
leiten. Sonst wie bisher 404.

- **302, nicht 301:** Das Ziel hängt vom Browser ab und darf nicht dauerhaft gecacht werden
  (dazu `Vary: Accept-Language`).
- **Sprachwahl gibt es nur bei gleichnamigen Seiten** (derzeit 23, z. B. `status`, `blog`, `support`, `demo`, `crm`, `download`).
  Wo DE und EN verschiedene Slugs haben (`kalender`/`calendar`), greift die Regel nur für die
  jeweilige Sprache: `/kalender` → `/de/kalender`, `/calendar` → `/en/calendar`. Das ist so gewollt.
- Echte Dateien, Ordner und die bestehenden 301-Regeln haben Vorrang.

Umgesetzt wie skizziert, mit dem bereits vorhandenen `$lang_prefix`-Mapping aus
`/etc/nginx/conf.d/lang-negotiation.conf` (keine zweite `map` angelegt):

```nginx
location / {
    try_files $uri $uri.html $uri/ @lang;
}
location @lang {
    add_header Vary "Accept-Language" always;
    if (-f $document_root/$lang_prefix$uri.html) { return 302 /$lang_prefix$uri; }
    if (-f $document_root/de$uri.html)           { return 302 /de$uri; }
    if (-f $document_root/en$uri.html)           { return 302 /en$uri; }
    return 404;
}
```

Liegt als neues Snippet `/etc/nginx/snippets/lang-fallback.conf` auf docker.egroupware.org,
eingebunden in `www.egroupware.org` (`/root/egroupware.org/nginx.conf`) und
`staging.egroupware.org` direkt nach dem `wp-config-redirects.conf`-Include.

**Geprüft 25.11.2026:** `curl -sI -H "Accept-Language: de-DE" https://www.egroupware.org/status` →
302 auf `/de/status`; dasselbe mit `en-US` → `/en/status`; `/kalender` → `/de/kalender`;
`/calendar` → `/en/calendar`; `/gibtsnicht` → 404; `/` und bestehende 301-Regeln unverändert.

Status: eingerichtet am 25.11.2026

## Prüfstand 18.11.2026 (www.egroupware.org, neue Seite)

Alle alten Adressen aus den Tabellen unten wurden am 18.11.2026 auf www.egroupware.org
aufgerufen (ohne Weiterleitungen zu folgen). Hinweis: www2 zeigt vorübergehend noch die alte
WordPress-Seite und ist für diese Prüfung nicht maßgeblich. Ergebnis:

- **Keine einzige Server-301 eingerichtet.** Alle Einträge stehen daher zu Recht auf *offen*.
- **Alle Adressen mit Meta-Refresh-Datei → 200** (Spalte „Übergang“). Nach dem Einrichten der
  301 kann die jeweilige HTML-Datei aus dem Repo gelöscht werden.
- **Kundenstimmen und `/en/privacy-policy` → 404:** Erwartet, es gibt keine Übergangsdatei.
  Diese brauchen die 301 am dringendsten.
- **Neu seit 18.11.2026:** Design-Vorschauseiten `/de/vorschau-design-*` gelöscht → 301 auf `/de/`
  (siehe erste Tabelle).

**Prüfen nach dem Einrichten:** Für jede Zeile `curl -s -o /dev/null -w "%{http_code} %{redirect_url}"`
auf die alte Adresse – erwartet wird `301` mit der neuen Adresse aus der Tabelle. Danach Status
auf *eingerichtet am …* setzen und die Meta-Refresh-Dateien entfernen.

## Prüfstand 19.11.2026 (301 eingerichtet)

Alle 301-Weiterleitungen aus den vier Tabellen unten (64 Adressen, inkl. der
`/de/vorschau-design-*`-Regel) sind jetzt serverseitig per nginx eingerichtet (gemeinsames
Snippet, von www.egroupware.org und staging.egroupware.org eingebunden) und stichprobenartig
verifiziert. Status entsprechend auf *eingerichtet am 19.11.2026* gesetzt; die 41 Meta-Refresh-
Dateien sind aus dem Repo gelöscht, Übergang auf „–“ gesetzt.

Zum Abschnitt „Beim Umstieg von WordPress prüfen“ unten – Ergebnis der Tests gegen
www.egroupware.org:

- Schrägstrich am Ende (`/de/preise/`) → **404**, nicht wie gehofft die Seite ohne Schrägstrich.
- `.html`-Adressen (`/de/preise.html`) → **200**, wird direkt ausgeliefert statt auf die Adresse
  ohne `.html` weiterzuleiten (doppelter Inhalt unter zwei Adressen).
- `/feed`, `/de/feed`, `/en/feed` → **404**; `/de/feed.xml` und `/en/feed.xml` funktionieren.
- `/wp-content/uploads/…` → **404** wie erwartet.

Das sind keine der oben gelisteten Einzeladressen, sondern Muster.

## Zusammenfassung 19.11.2026: was erledigt ist, was offen bleibt

**Erledigt:**

- Alle 64 Adressen aus den vier Tabellen unten: 301 live auf www.egroupware.org und
  staging.egroupware.org (gemeinsames nginx-Snippet `weiterleitungen.conf`, stichprobenartig
  verifiziert). Status auf *eingerichtet am 19.11.2026* gesetzt.
- Die 41 Meta-Refresh-Dateien aus dem Repo gelöscht (Übergang → „–“), `staging` nach `main`
  gemergt, deployt.
- GitHub-Actions-Workflow für den Produktiv-Deploy umbenannt (hieß noch „currently
  www2.egroupware.org“ von vor dem Umzug).
- Drei der vier Muster aus „Beim Umstieg von WordPress prüfen“ sind jetzt ebenfalls per nginx
  gelöst (zweites gemeinsames Snippet `wp-migration-fixes.conf`, auf beiden Domains aktiv):
  - Schrägstrich am Ende (`/de/preise/`) → 301 auf die Adresse ohne Schrägstrich, sofern die
    passende `.html`-Datei existiert; echte Verzeichnis-Seiten (z. B. `/de/`, `/en/`) bleiben
    unverändert 200.
  - `.html`-Adressen (`/de/preise.html`) → 301 auf die Adresse ohne `.html`. Ausnahme bewusst:
    `.../index.html` wird NICHT umgeschrieben (sonst Redirect-Loop bei jeder Verzeichnis-Seite),
    bleibt also wie bisher direkt erreichbar – betrifft aber keine bekannte, verlinkte Adresse.
  - `/feed`, `/de/feed`, `/en/feed` → 301 auf `/de/feed.xml` bzw. `/en/feed.xml`. **Das nackte
    `/feed` zeigt vorerst auf die deutsche Fassung (Ralfs Entscheidung, 19.11.2026) – Birgit/
    Marketing können das bei Bedarf auf Englisch ändern, falls das die falsche Standardsprache
    ist.**

**Noch offen (Entscheidung bei Birgit/Marketing):**

- `/wp-content/uploads/…` → weiterhin 404. Die Bilder existieren nur noch auf www2 (altes
  WordPress, passwortgeschützt). Zwei ältere Presseartikel verlinken noch dorthin. Optionen:
  (a) so lassen (404), (b) die betroffenen Bilder einzeln kopieren/neu hochladen und gezielt
  umleiten, oder (c) `/wp-content/uploads/` serverseitig auf www2 durchreichen (würde eine
  Ausnahme vom Passwortschutz nur für diesen Pfad erfordern – echte Abwägung, keine reine
  Konfigänderung). Betrifft auch die zwei PDF-Weiterleitungen in der Tabelle unten
  (`/fileadmin/files/agb/...pdf`), deren Ziel ebenfalls unter `/wp-content/uploads/` liegt.
- `/smallpart-video-supported-learning-and-teaching/` (aus `wp-config.php`, Tabelle unten):
  keine erkennbare 1:1-Nachfolgeseite auf der neuen Seite gefunden. Bleibt vorerst 404 – wenn
  Birgit/Marketing eine passende Zielseite nennt, kann die Weiterleitung ergänzt werden.

## Weitere Weiterleitungen aus wp-config.php der alten WordPress-Seite (gefunden 19.11.2026)

Ralf hatte in der alten WordPress-Installation (`wp-config.php`, Kommentar „Ralf's changes“) ein
eigenes `$redirects`-Array, das noch **vor** dem eigentlichen WordPress-Start per `header()`+`exit`
griff – deshalb tauchten diese Adressen in keiner der bisherigen Prüfungen/Plugins auf. Beim
Umzug auf die neue statische Seite wurden sie übersehen. Alle unten stehenden (außer den beiden
offenen oben) sind jetzt per nginx nachgebaut und am 19.11.2026 live verifiziert (301, auf beiden
Domains).

| Alte Adresse | Neue Adresse | Hinweis | Status |
| - | - | - | - |
| `/changelog` | `https://github.com/EGroupware/egroupware/releases` | unverändert (externes Ziel) | eingerichtet am 19.11.2026 |
| `/forum` | `https://help.egroupware.org/` | Ziel in `wp-config.php` war `help.egropware.org` (Tippfehler, fehlendes „u“, lässt sich nicht auflösen) – hier korrigiert | eingerichtet am 19.11.2026 |
| `/EPL` | `/de/community-edition-vs-epl` | Altes relatives Ziel (`/egroupware-ce-vs-epl`) existiert nicht mehr; Standard Deutsch, analog zur `/feed`-Entscheidung | eingerichtet am 19.11.2026 |
| `/epl` | `/de/community-edition-vs-epl` | s.o. | eingerichtet am 19.11.2026 |
| `/products` | `/de/community-edition-vs-epl` | s.o. | eingerichtet am 19.11.2026 |
| `/egroupware-support/` | `/de/support` | altes Ziel `/professional-support` existiert nicht mehr | eingerichtet am 19.11.2026 |
| `/happy-people/partners/` | `/de/technologiepartner` | altes Ziel `/partner` existiert nicht mehr | eingerichtet am 19.11.2026 |
| `/collabora-office/` | `/de/preise#Onlineoffice` | Anker aus dem Original übernommen, nicht neu geprüft | eingerichtet am 19.11.2026 |
| `/rocketchat/` | `/de/chat` | altes Ziel `/chat` (ohne Sprachpräfix) existiert so nicht mehr | eingerichtet am 19.11.2026 |
| `/start/rss.xml` | `/feed` | läuft in die bestehende `/feed`-Regel (→ `/de/feed.xml`) | eingerichtet am 19.11.2026 |
| `/index.php?module=news_admin&cat_id=95,200` | `/feed` | alte TYPO3-Adresse, läuft in die bestehende `/feed`-Regel | eingerichtet am 19.11.2026 |
| `/index.php?module=news_admin&cat_id=3,200` | `/feed` | alte TYPO3-Adresse, läuft in die bestehende `/feed`-Regel | eingerichtet am 19.11.2026 |
| `/fileadmin/files/agb/EGroupware-Geschaeftsbedingungen.pdf` | `/wp-content/uploads/2016/10/EGroupware_terms_and_conditions.pdf` | Ziel liegt unter `/wp-content/uploads/`, siehe offener Punkt oben | offen |
| `/fileadmin/files/agb/EGroupware-terms-and-conditions.pdf` | `/wp-content/uploads/2016/10/EGroupware_terms_and_conditions.pdf` | s.o. | offen |
| `/etemplate2.0.dtd` | GitHub-Rohdatei (`doc/etemplate2/etemplate2.0.dtd`, master) | unverändert (externes Ziel); evtl. noch von alten EGroupware-Installationen als Schema-URL referenziert | eingerichtet am 19.11.2026 |
| `/etemplate2.0.rng` | GitHub-Rohdatei (`doc/etemplate2/etemplate2.0.rng`, master) | s.o. | eingerichtet am 19.11.2026 |
| `/etemplate2.dtd` | GitHub-Rohdatei (`doc/etemplate2/etemplate2.dtd`, master) | s.o. | eingerichtet am 19.11.2026 |
| `/etemplate2.rng` | GitHub-Rohdatei (`doc/etemplate2/etemplate2.rng`, master) | s.o. | eingerichtet am 19.11.2026 |
| `/smallpart-video-supported-learning-and-teaching/` | `/video-supported-learning` | altes Ziel existiert nicht mehr, keine passende Nachfolgeseite gefunden | offen, siehe offener Punkt oben |

Nginx-Snippet: `/etc/nginx/snippets/wp-config-redirects.conf`, eingebunden direkt nach
`wp-migration-fixes.conf` auf www.egroupware.org und staging.egroupware.org.

## Seiten zusammengelegt oder entfernt

| Alte Adresse | Neue Adresse | Grund | Seit | Übergang | Status |
| - | - | - | - | - | - |
| `/de/warum-cloud` | `/de/cloud-oder-eigener-server` | Zusammengelegt zur Vergleichsseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/de/warum-eigeninstallation` | `/de/cloud-oder-eigener-server` | Zusammengelegt zur Vergleichsseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/why-cloud` | `/en/cloud-or-own-server` | Zusammengelegt zur Vergleichsseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/why-on-premise` | `/en/cloud-or-own-server` | Zusammengelegt zur Vergleichsseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/de/kollaborationswerkzeuge` | `/de/funktionen` | Seite entfernt (Doppelung) | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/collaboration-tools` | `/en/features` | Seite entfernt (Doppelung) | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/de/integrationspartner` | `/de/technologiepartner` | Zusammengelegt zur Partnerseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/integration-partners` | `/en/technology-partners` | Zusammengelegt zur Partnerseite | 08.11.2026 | – | eingerichtet am 19.11.2026 |
| `/de/egroupware-26` | `/de/was-ist-neu` | Release-Seite verallgemeinert | 09.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/egroupware-26` | `/en/whats-new` | Release-Seite verallgemeinert | 09.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/privacy-policy` | `/en/privacy` | Alte Adresse der Datenschutzerklärung (WordPress), wird z. B. bei meetergo verlinkt | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/de/vorschau-design-*` (original, a–e) | `/de/` | Design-Vorschauseiten entfernt (waren noindex, nur einen Tag auf main) | 18.11.2026 | – | eingerichtet am 19.11.2026 |
| `/fr/instance-non-trouvee` | `/en/noinstancefound` | „Instanz nicht gefunden“-Seite (Ziel der Cloud-Weiterleitung) nur noch DE/EN; andere Sprachen → Englisch | 19.11.2026 | – | eingerichtet am 22.12.2026 |
| `/es/instancia-no-encontrada` | `/en/noinstancefound` | „Instanz nicht gefunden“-Seite (Ziel der Cloud-Weiterleitung) nur noch DE/EN; andere Sprachen → Englisch | 19.11.2026 | – | eingerichtet am 22.12.2026 |
| `/fr/*`, `/es/*`, `/it/*` (alle übrigen Adressen) | `/en/` | Website nur noch DE/EN, frühere WPML-Sprachen werden auf Englisch geleitet (Entscheidung Birgit 19.11.2026). Die beiden Einzelregeln darüber haben Vorrang. | 19.11.2026 | – | eingerichtet am 22.12.2026 |

## Kundenstimmen umbenannt

| Alte Adresse | Neue Adresse | Grund | Seit | Übergang | Status |
| - | - | - | - | - | - |
| `/de/kundenstimmen/michael-engelhardt-geschaeftsfuehrer-der-igu-tragwerksplanung` | `/de/kundenstimmen/igu-tragwerksplanung` | Stimme ohne Namen | 05.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/testimonials/michael-engelhardt-managing-director-of-igu-tragwerksplanung` | `/en/testimonials/igu-tragwerksplanung` | Stimme ohne Namen | 05.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/testimonials/michael-engelhardt-director-general-de-igu-tragwerksplanung` | `/en/testimonials/igu-tragwerksplanung` | Spanische Dublette entfernt | 05.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/testimonials/gerd-weinzierl-gerd-weinzierl-director-de-la-autoescuela-weinzierl` | `/en/testimonials/gerd-weinzierl-gerd-weinzierl-managing-director-driving-school-weinzie` | Spanische Dublette entfernt | 05.11.2026 | – | eingerichtet am 19.11.2026 |

## Kundenstimmen entfernt → Übersicht

Kunden, deren Stimme nicht mehr verwendet wird. Weiterleitung auf die Übersicht der Kundenstimmen.

| Alte Adresse | Neue Adresse | Seit | Status |
| - | - | - | - |
| `/de/kundenstimmen/andreas-lehmann-zentrum-fuer-brennstoffzellen-technologie` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/andreas-meier-stadt-detmold-schul-informationstechnik` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/frank-michel-michel-ingenieure-gmbh` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/frank-pruskil-qcons-gmbh` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/lutz-seidel-lutz-seidel-esa-elektroschaltanlagen-gmbh` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/michael-grau-institut-fuer-prozessoptimierung` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/michael-schacht-fachlehrer-fuer-kunst-und-berater-fuer-schulentwicklun` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/de/kundenstimmen/silvia-gross-max-planck-institut-fuer-plasmaphysik-institut-greifswald` | `/de/kundenstimmen` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/andreas-lehmann-the-hydrogen-and-fuel-cell-center-zbt` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/andreas-meier-stadt-detmold-school-information-technology` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/christian-herzog-christian-herzog-jefe-de-informatica-departamento-de-` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/frank-michel-michel-ingenieure-gmbh` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/frank-pruskil-qcons-gmbh` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/lutz-seidel-lutz-seidel-esa-elektroschaltanlagen-gmbh` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/michael-grau-institut-fuer-prozessoptimierung-und-informationstechnolo` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/michael-schacht-gymnasium-edenkoben` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |
| `/en/testimonials/silvia-gross-max-planck-institut-fuer-plasmaphysik-institut-greifswald` | `/en/testimonials` | 05.11.2026 | eingerichtet am 19.11.2026 |

## Beim Umstieg von WordPress prüfen

Keine konkreten Weiterleitungen, sondern Punkte, die Ralf beim Umschalten von www.egroupware.org
auf die statische Seite einmal testen sollte:

- Alte WordPress-Adressen mit Schrägstrich am Ende (`/de/preise/`) landen auf der Seite ohne
  Schrägstrich (`/de/preise`).
- Aufrufe mit `.html` (`/de/preise.html`) landen auf der Adresse ohne `.html`.
- Bisherige Feed-Adressen von WordPress (z. B. `/feed`, `/de/feed`) zeigen auf `/de/feed.xml`
  bzw. `/en/feed.xml`.
- Externe Links auf Bilder unter `/wp-content/uploads/…` – entscheiden, ob sie weiterleiten oder
  wegfallen dürfen (zwei ältere Presseartikel binden noch Bilder von dort ein).

## Beispiel für nginx

```nginx
# in den server-Block für www.egroupware.org
location = /de/warum-cloud               { return 301 /de/cloud-oder-eigener-server; }
location = /de/warum-eigeninstallation   { return 301 /de/cloud-oder-eigener-server; }
location = /en/why-cloud                 { return 301 /en/cloud-or-own-server; }
location = /en/why-on-premise            { return 301 /en/cloud-or-own-server; }
location = /de/kollaborationswerkzeuge   { return 301 /de/funktionen; }
location = /en/collaboration-tools       { return 301 /en/features; }
location = /de/integrationspartner     { return 301 /de/technologiepartner; }
location = /en/integration-partners    { return 301 /en/technology-partners; }
# … weitere Zeilen nach demselben Muster aus den Tabellen oben
```

## Fremdsprachige und leere Beiträge im englischen Bereich entfernt

Alte WPML-Übersetzungen (ES, IT, FR, teils DE) und leere Beiträge, die unter `en/` lagen. Ziel ist jeweils die englische Fassung.

| Alte Adresse | Neue Adresse | Grund | Seit | Übergang | Status |
| - | - | - | - | - | - |
| `/en/allgemein/egroupware-21-1-webinarankuendigung-zur-cti-telefonintegration` | `/en/news/egroupware-21-1-webinarannouncement-on-cti-telephone-integration` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/allgemein/telefonintegration-in-egroupware-cti-integration-am-beispiel-von-placetel` | `/en/webinars/telephone-integration-in-egroupware-cti-integration-using-placetel` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/allgemein/placetel-integration-in-egroupware` | `/en/news/egroupware-21-1-release-announcement-and-placetel-webinar-recording` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/allgemein/opensource-com-spannender-egroupware-artikel-erste-schritte-mit-egroupware` | `/en/blog` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/allgemein/smart-collaboration-egroupware-und-managed-davx%e2%81%b5-steigern-die-produktivitaet-der-stadtverwaltung-jena` | `/en/news/smart-collaboration-egroupware-and-managed-davx5-enhance-productivity-at-jena-city-council` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/egroupware-in-the-press/datacenter-insider-los-usuarios-deciden-el-desarrollo-de-egroupware-2` | `/en/egroupware-in-the-press/datacenter-insider-users-decide-egroupware-development` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/egroupware-in-the-press/egroupware-17-1-con-collabora-fusion-de-groupware-clasico-y-servidor-de-archivos-con-oficina-en-linea-2` | `/en/egroupware-in-the-press/egroupware-17-1-collabora-merger-classic-groupware-file-server-online-office` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/events/chemnitzer-linux-tage-2021-egroupware-im-home-office-und-in-bildungseinrichtungen-2` | `/en/events/chemnitzer-linux-tage-2021-egroupware-in-the-home-office-and-in-educational-institutions` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/general/egroupware-16-1-2` | `/en/general/egroupware-16-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/annuncio-del-rilascio-di-egroupware-21-1-e-registrazione-del-webinar-di-placetel-2` | `/en/news/egroupware-21-1-release-announcement-and-placetel-webinar-recording` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/collabora-3-1-disponible-con-egroupware-2` | `/en/news/collabora-3-1-available-with-egroupware` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/egroupware-14-1-pubblicato-2` | `/en/news/egroupware-14-1-released` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/egroupware-21-1-annuncio-del-webinar-sullintegrazione-telefonica-cti-2` | `/en/news/egroupware-21-1-webinarannouncement-on-cti-telephone-integration` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/egroupware-21-1-freigegeben-2` | `/en/news/egroupware-21-1-released` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/egroupware-soutient-le-proces-contre-microsoft-2` | `/en/news/egroupware-supports-lawsuit-against-microsoft` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/giornata-delleducazione-aperta-2021` | `/en/events/open-education-day-2021` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/integrazione-di-placetel-in-egroupware` | `/en/news/egroupware-21-1-release-announcement-and-placetel-webinar-recording` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/nouvelles-fonctionnalites-et-applications-dans-egroupware-21-1-2` | `/en/news/new-features-and-applications-in-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/pre-annonce-de-la-version-egroupware-21-1-2` | `/en/news/release-pre-announcement-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/pre-annuncio-di-rilascio-egroupware-21-1-2` | `/en/news/release-pre-announcement-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/pressemitteilung-vorankuendigung-release-egroupware-21-1-2` | `/en/news/release-pre-announcement-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/seminaires-web-sur-egroupware-21-1-2` | `/en/news/webinars-on-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/sortie-degroupware-21-1-2` | `/en/news/egroupware-21-1-released` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/news/webinare-zu-egroupware-21-1-2` | `/en/news/webinars-on-egroupware-21-1` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/egroupware-16-1-informacion-actualizada-2` | `/en/webinars/egroupware-16-1-update-infos` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/integracion-telefonica-en-egroupware-integracion-cti-con-el-ejemplo-de-placetel-2` | `/en/webinars/telephone-integration-in-egroupware-cti-integration-using-placetel` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/integration-telephonique-dans-egroupware-integration-cti-a-laide-de-lexemple-de-placetel` | `/en/webinars/telephone-integration-in-egroupware-cti-integration-using-placetel` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/smart-working-educazione-e-scuole-2` | `/en/webinars/smart-working-educations-and-schools` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/taller-de-configuracion-de-placetel-consejos-y-trucos-2` | `/en/webinars/placetel-configuration-workshop` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/telefonintegration-in-egroupware-cti-integration-am-beispiel-von-placetel-2` | `/en/webinars/telephone-integration-in-egroupware-cti-integration-using-placetel` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |
| `/en/webinars/webinaire-smallpart-avec-examens-2` | `/en/webinars/smallpart-webinar-with-exams` | Fremdsprachig/leer im englischen Bereich | 10.11.2026 | – | eingerichtet am 19.11.2026 |

## Seiten umbenannt

| Alte Adresse | Neue Adresse | Grund | Seit | Übergang | Status |
|---|---|---|---|---|---|
| `/de/caldav-synchronisierer` | `/de/erweiterungen` | Seite in „Erweiterungen“ umbenannt (Wunsch Eva) | 04.12.2026 | – | eingerichtet am 22.12.2026 |
| `/en/caldav-synchronizer` | `/en/extensions` | Page renamed to “Extensions” | 04.12.2026 | – | eingerichtet am 22.12.2026 |
| `/de/community-edition-vs-epl` | `/de/community-edition-vs-pro` | „EPL“ heißt jetzt „PRO“ (Wunsch Eva) | 04.12.2026 | – | eingerichtet am 22.12.2026 |
| `/en/community-edition-vs-epl` | `/en/community-edition-vs-pro` | “EPL” renamed to “PRO” | 04.12.2026 | – | eingerichtet am 22.12.2026 |
| `/de/egroupware-ce-vs-epl` | `/de/community-edition-vs-pro` | Alte WordPress-Adresse des Vergleichs CE/EPL (Lesezeichen Birgit) | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/en/egroupware-ce-vs-epl` | `/en/community-edition-vs-pro` | Old WordPress address of the CE/EPL comparison | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/en/applications` | `/en/features` | Alte Adresse der Anwendungsübersicht | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/de/applications`, `/de/anwendungen` | `/de/funktionen` | Alte Adresse der Anwendungsübersicht | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/application`, `/en/application` | `/en/features` | Einzahl, Hinweis Stefan U. | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/de/application` | `/de/funktionen` | Einzahl | 22.12.2026 | – | eingerichtet am 22.12.2026 |
| `/applications` | `/de/funktionen` bzw. `/en/features` nach Browsersprache (302, wie Sprachregel) | Ohne Sprachkürzel; die Sprachregel greift nicht, weil DE und EN andere Namen haben | 22.12.2026 | – | eingerichtet am 22.12.2026 |
