"""La date du jour est celle de l'Algérie, quel que soit le réglage du serveur : à l'heure universelle, « aujourd'hui »
serait encore la veille entre minuit et 1 h (papiers, pleins, entretiens, rappels)."""
from datetime import date, datetime, timedelta, timezone

ALGIERS = timezone(timedelta(hours=1))   # l'Algérie ne change pas d'heure (UTC+1 toute l'année)


def today_algiers() -> date:
    return datetime.now(timezone.utc).astimezone(ALGIERS).date()
