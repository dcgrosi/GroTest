// GT-SPRACHWAHL-3012 · Dennis Christian Großer · ORCID 0009-0001-0727-9505
function sprachwahlModul(){
 const nichtleer=s=>typeof s==="string"&&s.trim().length>0;
 function kennung(tag){
   if(!nichtleer(tag))return null;
   try{const p=new Intl.Locale(tag.trim());if(!p.language||["und","mul","zxx","mis"].includes(p.language)||p.baseName.toLowerCase()==="und")return null;return p.baseName;}catch{return null;}
 }
 function paket(tag){const k=kennung(tag);if(!k)return null;const p=new Intl.Locale(k);if(p.language==="zh")return p.script==="Hant"||(!p.script&&["TW","HK","MO"].includes(p.region))?"zh-Hant":"zh";return p.script?`${p.language}-${p.script}`:p.language;}
 function ausRanking(ergebnisse,text){
   if(!nichtleer(text)||[...text.matchAll(/\p{L}/gu)].length<8)return {status:"LUECKE",grund:"Text zu kurz für sichere automatische Erkennung."};
   const v=(Array.isArray(ergebnisse)?ergebnisse:[]).filter(x=>kennung(x?.detectedLanguage)&&typeof x.confidence==="number"&&Number.isFinite(x.confidence)&&x.confidence>=0&&x.confidence<=1).sort((a,b)=>b.confidence-a.confidence);
   if(!v.length||v[0].confidence<0.8||(v[1]&&v[0].confidence-v[1].confidence<0.15))return {status:"LUECKE",grund:"Sprache nicht ausreichend eindeutig; bitte bestätigen."};
   return {status:"ERKANNT",sprache:kennung(v[0].detectedLanguage),konfidenz:v[0].confidence,quelle:"Erkennungsmodell; Vorschlag, nicht bestätigt"};
 }
 async function erkenne(text,{bestaetigteSprache,detektor}={}){
   if(!nichtleer(text))return {status:"LUECKE",grund:"Nachricht fehlt."};
   if(bestaetigteSprache!==undefined){const k=kennung(bestaetigteSprache);return k?{status:"BESTAETIGT",sprache:k,quelle:"bestätigte Nachrichten-/Empfängersprache"}:{status:"LUECKE",grund:"Sprachkennung ungültig."};}
   if(typeof detektor!=="function")return {status:"LUECKE",grund:"Kein Erkennungsmodul verfügbar; Original bleibt."};
   try{return ausRanking(await detektor(text),text)}catch(e){return {status:"LUECKE",grund:e?.message||"Erkennung nicht verfügbar."}}
 }
 async function auswahl(von,zu,module){
   const s=kennung(von),t=kennung(zu);
   if(!s||!t)return {status:"LUECKE",grund:"Absender- oder Empfängersprache fehlt."};
   if(paket(s)===paket(t))return {status:"GLEICHE_SPRACHE",von:s,zu:t};
   let vorbereitung=null;
   for(const m of Array.isArray(module)?module:[]){
     if(!m||m.lokal!==true||!nichtleer(m.name)||typeof m.verfuegbar!=="function"||typeof m.uebersetze!=="function")continue;
     try{let a=await m.verfuegbar(paket(s),paket(t));if(a==="available")return {status:"VERFUEGBAR",von:s,zu:t,paketVon:paket(s),paketZu:paket(t),modul:m};if(a==="downloadable"||a==="downloading")vorbereitung??={status:"MODELL_VORBEREITEN",von:s,zu:t,paketVon:paket(s),paketZu:paket(t),modul:m};}catch{}
   }
   return vorbereitung??{status:"LUECKE",von:s,zu:t,grund:"Kein lokales Sprachmodul für dieses Paar verfügbar."};
 }
 async function entwurf({richtung,text,kennung:msgId,originalQuelle,kontext,bestaetigteSprache,empfaengerSprache,detektor,module,downloadErlaubt=false}){
   if(!nichtleer(text)||!nichtleer(msgId)||!nichtleer(originalQuelle)||!nichtleer(kontext)||!["eingang","ausgang"].includes(richtung))return {status:"LUECKE",grund:"Original, Kontext, Kennung oder Richtung fehlt."};
   let source=richtung==="ausgang"?await erkenne(text,{bestaetigteSprache:"de"}):await erkenne(text,{bestaetigteSprache,detektor});
   if(!source.sprache)return {...source,original:text};
   let target=richtung==="eingang"?"de":kennung(empfaengerSprache);
   if(!target)return {status:"LUECKE",grund:"Sprache des Gesprächspartners nicht bekannt.",original:text};
   let route=await auswahl(source.sprache,target,module);
   if(route.status==="GLEICHE_SPRACHE")return {status:"GLEICHE_SPRACHE",original:text,sprache:source.sprache};
   if(!route.modul||route.status==="MODELL_VORBEREITEN"&&downloadErlaubt!==true)return {status:route.status,grund:route.grund||"Lokales Sprachmodell vorbereiten; Zustimmung erforderlich.",original:text,von:source.sprache,zu:target};
   try{
     let zieltext=await route.modul.uebersetze(text,route.paketVon,route.paketZu,{downloadErlaubt:downloadErlaubt===true});
     if(!nichtleer(zieltext))throw Error("Übersetzung leer.");
     let rueckuebersetzung=null;
     let r=await auswahl(target,source.sprache,module);
     if(r.status==="VERFUEGBAR"||r.status==="MODELL_VORBEREITEN"&&downloadErlaubt===true)try{rueckuebersetzung=await r.modul.uebersetze(zieltext,r.paketVon,r.paketZu,{downloadErlaubt:downloadErlaubt===true});}catch{}
     return Object.freeze({status:"UNGEPRUEFTER_ZWILLING",kennung:msgId,originalQuelle,kontext,original:Object.freeze({sprache:source.sprache,text}),zwilling:Object.freeze({sprache:target,text:zieltext}),rueckuebersetzung,sprachbeleg:source,modul:route.modul.name,bedeutungspruefung:false,versandFreigegeben:false});
   }catch(e){return {status:"LUECKE",grund:e?.message||"Lokale Übersetzung fehlgeschlagen.",original:text,von:source.sprache,zu:target}}
 }
 function chromeLokal(api,fortschritt=()=>{}){
   const monitor=m=>m.addEventListener("downloadprogress",e=>fortschritt(e.loaded));
   async function detector(text,downloadErlaubt=false){
     const d=api.LanguageDetector;if(!d||typeof d.availability!=="function")throw Error("Spracherkennung ist in diesem Browser nicht verfügbar.");
     const a=await d.availability();if(a==="unavailable")throw Error("Spracherkennung auf diesem Gerät nicht verfügbar.");
     if(a!=="available"&&downloadErlaubt!==true)throw Error("Lokales Erkennungsmodell muss zuerst vorbereitet werden.");
     let obj=await d.create({monitor});try{return await obj.detect(text)}finally{obj.destroy?.();}
   }
   const modul={name:"Browser-Sprachmodul (lokal)",lokal:true,verfuegbar:async(s,t)=>api.Translator?.availability?await api.Translator.availability({sourceLanguage:s,targetLanguage:t}):"unavailable",
   uebersetze:async(text,s,t,opts)=>{const a=await modul.verfuegbar(s,t);if(a==="unavailable"||a!=="available"&&opts.downloadErlaubt!==true)throw Error("Sprachpaket nicht verfügbar oder nicht vorbereitet.");
     const tr=await api.Translator.create({sourceLanguage:s,targetLanguage:t,monitor});try{if(typeof tr.measureInputUsage==="function"&&typeof tr.inputQuota==="number"&&await tr.measureInputUsage(text)>tr.inputQuota)throw Error("Nachricht zu lang für dieses Sprachmodul.");return await tr.translate(text)}finally{tr.destroy?.();}}};
   return {detector,modul};
 }
 return {kennung,paket,ausRanking,erkenne,auswahl,entwurf,chromeLokal};
}
export const {kennung,paket,ausRanking,erkenne,auswahl,entwurf,chromeLokal}=sprachwahlModul();
