import * as modul from './zwillingsuebersetzung.mjs';
function prueflauf(modul){
  const {pruefkarte,ausgabe}=modul;
  const basis={kennung:"GT-ZWILLING-TEST-1",originalQuelle:"Testoriginal: Dennis, 30.12.2026",originalSprache:"de",originalDeutsch:"Danke für die Rückmeldung! Wenn noch was offen ist, könnt ihr gerne fragen. Fragen kostet nichts. Wer nicht fragt, bleibt dumm. ✌️🌀⚡💫💥✌️",kontext:"Freundlicher Dank unter einer Projekt-Rückmeldung; scherzhaft, nicht herabsetzend.",zielsprache:"en",zieltext:"Thanks for the feedback! If there's anything still open, feel free to ask. Asking costs nothing. If you don't ask, you don't learn. ✌️🌀⚡💫💥✌️",rueckuebersetzungDeutsch:"Danke für die Rückmeldung! Wenn noch etwas offen ist, fragt gerne. Fragen kostet nichts. Wer nicht fragt, lernt nichts. ✌️🌀⚡💫💥✌️"};
  const mark={pruefer:"Navi – KI-Gegenprobe",begruendung:"Sinn, freundliche Einladung und scherzhafter Ton erhalten; keine wörtliche Beleidigung.",deutschBestaetigt:true,zielspracheBestaetigt:true,bedeutungErhalten:true,kontextErhalten:true,tonErhalten:true,originalbezugBestaetigt:true};
  const opt=e=>({...mark,gepruefteKarte:pruefkarte(e)});
  const befunde=[];function check(name,fn){if(!fn())throw Error(name);befunde.push({name,status:"BESTANDEN"});}
  const block=(fn)=>{try{fn();return false}catch{return true}};
  const out=ausgabe(basis,opt(basis));
  check("Deutsch zuerst",()=>out.formatierteAusgabe.startsWith("Deutsch – Original\n\n"+basis.originalDeutsch));
  check("Englisch danach",()=>out.formatierteAusgabe.endsWith(basis.zieltext));
  check("Original unverändert",()=>out.originalDeutsch===basis.originalDeutsch);
  check("Originalbezug intern erhalten",()=>out.originalQuelle===basis.originalQuelle);
  check("Rückübersetzung separat erhalten",()=>out.rueckuebersetzungDeutsch===basis.rueckuebersetzungDeutsch);
  check("Keine Versandfreigabe",()=>out.versandFreigegeben===false&&out.status==="GEPRUEFTER_ENTWURF");
  const cn={...basis,kennung:"GT-ZWILLING-TEST-2",originalDeutsch:"Fragen kostet nichts.",zielsprache:"zh-Hans",zieltext:"提问不花钱。",rueckuebersetzungDeutsch:"Fragen kostet nichts."};
  check("Chinesischer Zwilling",()=>ausgabe(cn,opt(cn)).formatierteAusgabe.endsWith("提问不花钱。"));
  for(const f of ["kennung","originalQuelle","originalDeutsch","kontext","zielsprache","zieltext","rueckuebersetzungDeutsch"])check("Fehlendes Feld "+f,()=>block(()=>pruefkarte({...basis,[f]:""})));
  check("Nicht deutscher Ausgang",()=>block(()=>pruefkarte({...basis,originalSprache:"en"})));
  check("Deutsch als Ziel",()=>block(()=>pruefkarte({...basis,zielsprache:"de-DE"})));
  check("Identischer Zieltext",()=>block(()=>pruefkarte({...basis,zieltext:basis.originalDeutsch})));
  check("Fehlende Prüfung",()=>block(()=>ausgabe(basis,null)));
  check("Fehlender Prüfer",()=>block(()=>ausgabe(basis,{...opt(basis),pruefer:""})));
  check("Fehlende Begründung",()=>block(()=>ausgabe(basis,{...opt(basis),begruendung:""})));
  for(const f of ["deutschBestaetigt","zielspracheBestaetigt","bedeutungErhalten","kontextErhalten","tonErhalten","originalbezugBestaetigt"])for(const v of [false,1,"true"])check("Strenge Prüfung "+f+" "+String(v),()=>block(()=>ausgabe(basis,{...opt(basis),[f]:v})));
  for(const f of ["kennung","originalQuelle","originalDeutsch","kontext","zielsprache","zieltext","rueckuebersetzungDeutsch"])check("Veraltete Prüfung "+f,()=>block(()=>ausgabe({...basis,[f]:f==="zielsprache"?"fr":basis[f]+" verändert"},opt(basis))));
  return {anzahl:befunde.length,befunde,beispiel:out,grenze:"Strukturelle Prüfung und expliziter semantischer Prüfvermerk; kein autonomer Übersetzer oder Wahrheitsnachweis, kein Versand."};
}
console.log(JSON.stringify(prueflauf(modul),null,2));
