/** Date d'aujourd'hui en Algérie (UTC+1 toute l'année), « AAAA-MM-JJ », comme le serveur (`backend/app/clock.py`) :
 * à l'heure universelle, ce serait encore la veille entre minuit et 1 h. */
export const today = () => new Date(Date.now() + 3_600_000).toISOString().slice(0, 10);
