// GT-ZWILLING-3012 · Dennis Christian Großer · ORCID 0009-0001-0727-9505
// Interner Ausgangsprüfer; Originale und Übersetzungsmodul unverändert.
function zwillingsModul(){
  const nichtLeer=x=>typeof x==="string"&&x.trim().length>0;
  const felder=["kennung","originalQuelle","originalDeutsch","kontext","zielsprache","zieltext","rueckuebersetzungDeutsch"];
  function pruefkarte(e){
    if(!e||typeof e!=="object"||e.originalSprache!=="de")throw Error("LUECKE: deutsches Ausgangsoriginal");
    for(const f of felder)if(!nichtLeer(e[f]))throw Error("LUECKE: "+f);
    if(!/^[a-z]{2,3}(?:-[a-zA-Z0-9]{2,8})*$/.test(e.zielsprache)||e.zielsprache.toLowerCase().split("-")[0]==="de")throw Error("LUECKE: andere Zielsprache");
    if(e.originalDeutsch===e.zieltext)throw Error("LUECKE: identischer Zieltext; Ausnahme separat prüfen");
    return Object.freeze({originalSprache:"de",...Object.fromEntries(felder.map(f=>[f,e[f]]))});
  }
  function vergleich(a,b){return !!b&&["originalSprache",...felder].every(f=>a[f]===b[f]);}
  function ausgabe(e,p){
    const karte=pruefkarte(e);
    if(!p||!vergleich(karte,p.gepruefteKarte)||!nichtLeer(p.pruefer)||!nichtLeer(p.begruendung))throw Error("LUECKE: passende Gegenprobe fehlt");
    for(const f of ["deutschBestaetigt","zielspracheBestaetigt","bedeutungErhalten","kontextErhalten","tonErhalten","originalbezugBestaetigt"])if(p[f]!==true)throw Error("STOP: "+f);
    return Object.freeze({kennung:karte.kennung,originalQuelle:karte.originalQuelle,originalDeutsch:karte.originalDeutsch,zielsprache:karte.zielsprache,zieltext:karte.zieltext,kontext:karte.kontext,rueckuebersetzungDeutsch:karte.rueckuebersetzungDeutsch,pruefer:p.pruefer,begruendung:p.begruendung,formatierteAusgabe:"Deutsch – Original\n\n"+karte.originalDeutsch+"\n\n"+karte.zielsprache+" – sinngemäße Übersetzung\n\n"+karte.zieltext,status:"GEPRUEFTER_ENTWURF",versandFreigegeben:false});
  }
  return {pruefkarte,ausgabe};
}
export const {pruefkarte,ausgabe}=zwillingsModul();
