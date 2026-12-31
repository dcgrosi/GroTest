import * as modul from './spiegelansicht.mjs';
function spiegelTest(m){
  const rs=[];function check(n,b){if(!b)throw Error(n);rs.push(n);}const block=fn=>{try{fn();return false}catch{return true}};
  const a={kennung:"GT-VIEW-TEST-A",originalQuelle:"Synthetische Beispielkarte",kontext:"Dank",pruefer:"KI-Beispielprüfung",bedeutungspruefung:true,original:{sprache:"de",text:"Danke! Fragen kostet nichts. ✌️"},zwilling:{sprache:"en",text:"Thank you! Asking costs nothing. ✌️"}};
  const b={...a,kennung:"GT-VIEW-TEST-B",original:{sprache:"en",text:"Thank you for checking."},zwilling:{sprache:"de",text:"Danke für die Prüfung."}};
  const c={...a,kennung:"GT-VIEW-TEST-C",zwilling:{sprache:"zh-Hans",text:"谢谢！提问不花钱。"}};
  for(const [e,langs] of [[a,["de-DE","en-US"]],[b,["en-GB","de-DE"]],[c,["de","zh-CN"]]]){
    const vor=JSON.stringify(e), v=m.ansicht(e,langs[0]), w=m.ansicht(e,langs[1]);
    check(e.kennung+": Betrachter oben",v.oben.sprache.split("-")[0]===langs[0].split("-")[0]&&w.oben.sprache.split("-")[0]===langs[1].split("-")[0]);
    check(e.kennung+": Identischer Text vertauscht",v.oben.text===w.unten.text&&v.unten.text===w.oben.text);
    check(e.kennung+": Originalrolle unverändert",v.oben.rolle===w.unten.rolle&&v.unten.rolle===w.oben.rolle);
    check(e.kennung+": Spiegel zweimal",m.spiegel(m.spiegel(v)).oben.text===v.oben.text&&m.spiegel(m.spiegel(v)).unten.text===v.unten.text);
    check(e.kennung+": Original nicht geändert",JSON.stringify(e)===vor);
    check(e.kennung+": Herkunft bleibt",v.originalQuelle===w.originalQuelle&&v.kennung===w.kennung);
    check(e.kennung+": unbekannte Sprache zeigt Original",m.ansicht(e,"fr").oben.rolle==="Original"&&!m.ansicht(e,"fr").passendeSprache);
    let els={};const doc={getElementById:id=>els[id]??(els[id]={})};m.anzeigen(e,langs[1],doc);
    check(e.kennung+": Anzeige rendert Text, Rolle und Sprachcode",els["oben-text"].textContent===w.oben.text&&els["oben-text"].lang===w.oben.sprache&&els["oben-label"].textContent.includes(w.oben.rolle));
  }
  check("Fehlende Gegenprüfung stoppt",block(()=>m.karte({...a,bedeutungspruefung:1})));
  check("Fehlende Herkunft stoppt",block(()=>m.karte({...a,originalQuelle:""})));
  check("Fehlender Zwilling stoppt",block(()=>m.karte({...a,zwilling:null})));
  check("Keine zwei Sprachen stoppt",block(()=>m.karte({...a,zwilling:{sprache:"de-AT",text:"Danke"}})));
  check("Kein deutscher Bezug stoppt",block(()=>m.karte({...a,original:{sprache:"fr",text:"Merci"}})));
  let x={kennung:a.kennung,originalQuelle:a.originalQuelle,originalDeutsch:a.original.text,zielsprache:"en",zieltext:a.zwilling.text,kontext:a.kontext,pruefer:a.pruefer,begruendung:"Sinn erhalten.",rueckuebersetzungDeutsch:"Danke. Fragen kostet nichts.",status:"GEPRUEFTER_ENTWURF",versandFreigegeben:false};
  check("Ausgangskarte einlesbar",m.ansicht(m.ausAusgang(x),"en").oben.text===a.zwilling.text);
  check("Ungeprüften Ausgang stoppen",block(()=>m.ausAusgang({...x,status:"OFFEN"})));
  check("Keine externe Sendefunktion",!Object.keys(m).some(k=>/versand|send|post/i.test(k)));
  return {anzahl:rs.length,bestanden:rs,beispiele:{eingang:m.ansicht(b,"de-DE"),ausgang:m.ansicht(a,"en-US")},grenze:"JavaScript-Logik und DOM-Attrappe getestet; keine echte Browser-Geräteprobe, automatische Übersetzung, Rechteänderung oder GitHub-Renderer-Anpassung."};
}
console.log(JSON.stringify(spiegelTest(modul),null,2));
