# KI & Open-Source Radar – 2026-12-24

_Automatisch kuratierte Auswahl aus 3 geprüften Neuerscheinungen._

---

### [Secret scanning adds CrowdStrike and GoDaddy detectors](https://blog.github.com/changelog/2026-12-23-secret-scanning-adds-crowdstrike-and-godaddy-detectors/)
- **Quelle:** GitHub Changelog
- **Was es macht:** Erweitert die Erkennungsabdeckung von GitHubs Secret Scanning um spezifische Detektoren für Tokens und Zugangsdaten von CrowdStrike und GoDaddy.
- **Warum relevant:** Verhindert das versehentliche Offenlegen kritischer Sicherheits- und Domain-Verwaltungs-Credentials im Quellcode.

### [Secret scanning adds a detector for Confluent](https://blog.github.com/changelog/2026-12-22-secret-scanning-adds-a-detector-for-confluent/)
- **Quelle:** GitHub Changelog
- **Was es macht:** Fügt dem GitHub Secret Scanning einen Detektor zur Identifizierung von Confluent-Zugangsdaten hinzu.
- **Warum relevant:** Schützt Streaming- und Apache-Kafka-Infrastrukturen vor unbefugtem Zugriff durch geleakte API-Schlüssel im Repository.

### [Public monitoring adds alerts for generic patterns](https://blog.github.com/changelog/2026-12-22-public-monitoring-adds-alerts-for-generic-patterns/)
- **Quelle:** GitHub Changelog
- **Was es macht:** Zeigt in der Enterprise-Ansicht für „Public monitoring“ nun Warnungen für generische Secret-Muster an, die keinem spezifischen Provider zugeordnet sind (wie private Schlüssel und Datenbank-Verbindungszeichenfolgen).
- **Warum relevant:** Erhöht die Sicherheit für Organisationen, indem auch generische Datenbank-Strings und Private Keys beim Durchsickern in öffentliche Repositories erfasst werden.
