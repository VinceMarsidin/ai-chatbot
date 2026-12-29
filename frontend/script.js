// Chatbot die stap voor stap vraagt en het advies bij de Flask-backend ophaalt.
const chat = document.getElementById("chat");
const knop = document.getElementById("chat-knop");
const berichten = document.getElementById("berichten");
const invoer = document.getElementById("invoer");
let opties;
let profiel;

function zeg(tekst, wie = "bot") {
  const el = document.createElement("div");
  el.className = "bericht " + wie;
  el.textContent = tekst; // textContent: invoer wordt nooit als HTML uitgevoerd
  berichten.appendChild(el);
  berichten.scrollTop = berichten.scrollHeight;
}

function maakKnop(tekst, klik, soort = "") {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = tekst;
  b.className = soort;
  b.onclick = () => klik(b);
  invoer.appendChild(b);
  return b;
}

async function start() {
  berichten.replaceChildren();
  invoer.replaceChildren();
  profiel = { opleiding: "", vakken: [], interesses: [] };
  try {
    const antwoord = await fetch("/api/opties");
    if (!antwoord.ok) throw new Error();
    opties = await antwoord.json();
  } catch {
    zeg("Ik kan de server niet bereiken. Draait de backend?");
    maakKnop("Opnieuw proberen", start);
    return;
  }
  vraagOpleiding();
}

function vraagOpleiding() {
  zeg("Hallo! Welke opleiding volg je?");
  invoer.replaceChildren();
  opties.opleidingen.forEach((naam) =>
    maakKnop(naam, () => {
      profiel.opleiding = naam;
      zeg(naam, "student");
      vraagCijfers();
    }, "keuze"));
}

function vraagCijfers() {
  zeg("Vul je cijfers in (1 tot 10) bij de vakken die je hebt behaald. Laat de rest leeg.");
  invoer.replaceChildren();
  const velden = opties.basisvakken.map((naam) => {
    const rij = document.createElement("label");
    rij.className = "rij";
    const veld = document.createElement("input");
    Object.assign(veld, { type: "number", min: 1, max: 10, step: 0.1 });
    rij.append(naam, veld);
    invoer.appendChild(rij);
    return [naam, veld];
  });
  maakKnop("Volgende", () => {
    if (velden.some(([, v]) => !v.checkValidity())) {
      zeg("Controleer je cijfers: alleen 1 tot 10, met 1 decimaal.");
      return;
    }
    profiel.vakken = velden
      .filter(([, v]) => v.value !== "")
      .map(([naam, v]) => ({ naam, cijfer: Number(v.value) }));
    zeg(profiel.vakken.map((v) => `${v.naam} ${v.cijfer}`).join(", ") || "Nog geen vakken", "student");
    vraagInteresses();
  });
}

function vraagInteresses() {
  zeg("Kies 1 tot 3 interesses.");
  invoer.replaceChildren();
  opties.interesses.forEach((naam) =>
    maakKnop(naam, (b) => {
      const i = profiel.interesses.indexOf(naam);
      if (i >= 0) profiel.interesses.splice(i, 1);
      else if (profiel.interesses.length < 3) profiel.interesses.push(naam);
      b.classList.toggle("gekozen", profiel.interesses.includes(naam));
    }, "keuze"));
  maakKnop("Geef advies", () => {
    if (profiel.interesses.length === 0) {
      zeg("Kies minstens 1 interesse.");
      return;
    }
    zeg(profiel.interesses.join(", "), "student");
    haalAdvies();
  });
}

async function haalAdvies() {
  invoer.replaceChildren();
  try {
    const antwoord = await fetch("/api/advies", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(profiel),
    });
    const data = await antwoord.json();
    if (!antwoord.ok) {
      zeg(data.fouten.join("\n"));
    } else {
      zeg(data.melding);
      data.aanbevelingen.forEach((a, i) => zeg(`${i + 1}. ${a.vak} (${a.niveau})\n${a.reden}`));
    }
  } catch {
    zeg("Er ging iets mis. Controleer of de backend draait.");
  }
  maakKnop("Opnieuw beginnen", start);
}

function openChat() {
  chat.hidden = false;
  knop.hidden = true;
  if (!berichten.hasChildNodes()) start();
}
knop.onclick = openChat;
document.getElementById("open-hero").onclick = openChat;
document.getElementById("sluit").onclick = () => {
  chat.hidden = true;
  knop.hidden = false;
};
