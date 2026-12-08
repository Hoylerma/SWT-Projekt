import { useEffect, useState } from "react";

export default function Rezepte() {
  const [rezepte, setRezepte] = useState(null);
  const [fehler, setFehler] = useState(null);

  useEffect(() => {
    async function laden() {
      try {
        const antwort = await fetch("/api/v1/rezepte");
        if (!antwort.ok) {
          throw new Error(`Status ${antwort.status}`);
        }
        setRezepte(await antwort.json());
      } catch (error) {
        setFehler(error.message);
      }
    }
    laden();
  }, []);

  return (
    <section>
      <h1>Rezepte</h1>
      {fehler && (
        <p role="alert">Rezepte konnten nicht geladen werden. Läuft das Backend? ({fehler})</p>
      )}
      {!fehler && rezepte === null && <p>Rezepte werden geladen …</p>}
      {rezepte?.length === 0 && <p>Noch keine Rezepte vorhanden.</p>}
      {rezepte?.length > 0 && (
        <ul>
          {rezepte.map((rezept) => (
            <li key={rezept.id}>
              {rezept.name} ({rezept.portionen} Portionen, {rezept.saison})
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
