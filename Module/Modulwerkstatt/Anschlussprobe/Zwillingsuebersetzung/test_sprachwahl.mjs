import * as modul from './sprachwahl.mjs';
async function pruefeSprachwahl(m){
 const rs=[];function check(n,b){if(!b)throw Error(n);rs.push(n)}
 for(const k of ["de-DE","en-GB","fr","ar","sw","zh-Hant","ja","ko","uk","pl","sr-Latn","hi","tlh"])check("Offene Kennung "+k,!!m.kennung(k));
 for(const k of ["","und","x","en_XX","mul","zxx"])check("Ungültig "+k,m.kennung(k)===null);
 check("Vereinfachtes Chinesisch",m.paket("zh-Hans")==="zh");check("Traditionelles Chinesisch",m.paket("zh-TW")==="zh-Hant");check("Andere Schriftsysteme nicht gleichgesetzt",m.paket("sr-Latn")!==m.paket("sr-Cyrl"));
 const txt="Thank you very much for helping.";const ranking=[{detectedLanguage:"en",confidence:.98},{detectedLanguage:"de",confidence:.01}];
 check("Englisch automatisch",m.ausRanking(ranking,txt).sprache==="en");check("Kurzer Text offen",m.ausRanking(ranking,"OK").status==="LUECKE");check("Mehrdeutig offen",m.ausRanking([{detectedLanguage:"en",confidence:.85},{detectedLanguage:"fr",confidence:.79}],txt).status==="LUECKE");check("Niedrige Konfidenz offen",m.ausRanking([{detectedLanguage:"en",confidence:.61}],txt).status==="LUECKE");
 check("Bestätigte Sprache ohne Modell",(await m.erkenne("OK",{bestaetigteSprache:"fr"})).sprache==="fr");
 check("Ohne Erkenner keine Vermutung",(await m.erkenne(txt)).status==="LUECKE");
 const calls=[];const local={name:"Test-Lokalmodul",lokal:true,verfuegbar:async(s,t)=>s==="en"&&t==="de"||s==="de"&&t==="en"?"available":"unavailable",uebersetze:async(x,s,t)=>{calls.push([x,s,t]);return s==="en"?"Vielen Dank für deine Hilfe.":txt}};
 const base={richtung:"eingang",text:txt,kennung:"TEST",originalQuelle:"synthetische Probe",kontext:"Dank",detektor:async()=>ranking,module:[local]};
 let q=await m.entwurf(base);check("Auswahl lokales Modul",q.modul===local.name);check("Original bleibt",q.original.text===txt);check("Deutsch wird Ziel",q.zwilling.sprache==="de");check("Rückübersetzung getrennt",q.rueckuebersetzung===txt&&calls.length===2);check("Nicht freigegeben",q.bedeutungspruefung===false&&q.versandFreigegeben===false);
 let out=await m.entwurf({...base,richtung:"ausgang",text:"Vielen Dank für deine Hilfe.",empfaengerSprache:"en-US"});check("Empfängersprache automatisch gewählt",out.zwilling.sprache==="en-US"&&out.original.sprache==="de");
 check("Kein Partner, kein Raten",(await m.entwurf({...base,richtung:"ausgang"})).status==="LUECKE");
 check("Nicht vorhandenes Paar",(await m.auswahl("sw","de",[local])).status==="LUECKE");
 check("Keine Cloudmodule",(await m.auswahl("en","de",[{...local,lokal:false}])).status==="LUECKE");
 const down={...local,verfuegbar:async()=>"downloadable"};check("Download ohne Zustimmung gestoppt",(await m.entwurf({...base,module:[down]})).status==="MODELL_VORBEREITEN");
 check("Gleiche Sprache keine Übersetzung",(await m.auswahl("de-DE","de",[local])).status==="GLEICHE_SPRACHE");
 const api={LanguageDetector:{availability:async()=>"available",create:async()=>({detect:async()=>ranking,destroy(){}})},Translator:{availability:async()=>"available",create:async({sourceLanguage})=>({translate:async()=>sourceLanguage==="en"?"Vielen Dank für deine Hilfe.":txt,destroy(){}})}};
 let chrome=m.chromeLokal(api);check("Browser-Schnittstelle mit Testdoppel",(await m.entwurf({...base,detektor:t=>chrome.detector(t),module:[chrome.modul]})).status==="UNGEPRUEFTER_ZWILLING");
 check("Browser ohne API stoppt",(await m.entwurf({...base,module:[m.chromeLokal({}).modul]})).status==="LUECKE");
 return {anzahl:rs.length,bestanden:rs,grenze:"Erkennung und Übersetzungsanbieter als Testdoppel geprüft, keine echte KI-Übersetzung oder Gerätesupport nachgewiesen."};
}
console.log(JSON.stringify(await pruefeSprachwahl(modul),null,2));
