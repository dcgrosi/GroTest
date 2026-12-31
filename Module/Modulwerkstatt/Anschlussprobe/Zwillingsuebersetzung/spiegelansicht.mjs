// GT-ZWILLING-ANSICHT-3012 · Dennis Christian Großer · ORCID 0009-0001-0727-9505
function spiegelModul(){
  const nichtLeer=s=>typeof s==="string"&&s.trim().length>0;
  const sprachcode=s=>nichtLeer(s)&&/^[a-z]{2,3}(?:-[a-zA-Z0-9]{2,8})*$/.test(s);
  function basis(s){return String(s??"").toLowerCase().split("-")[0]}
  function karte(e){
    if(!e||!nichtLeer(e.kennung)||!nichtLeer(e.originalQuelle)||!nichtLeer(e.kontext)||!nichtLeer(e.pruefer)||e.bedeutungspruefung!==true)throw Error("LUECKE: Herkunft, Kontext oder Prüfung");
    for(const f of ["original","zwilling"]){if(!e[f]||!sprachcode(e[f].sprache)||!nichtLeer(e[f].text))throw Error("LUECKE: "+f)}
    if(basis(e.original.sprache)===basis(e.zwilling.sprache))throw Error("LUECKE: keine zwei Sprachen");
    if(basis(e.original.sprache)!=="de"&&basis(e.zwilling.sprache)!=="de")throw Error("LUECKE: deutscher Bezug fehlt");
    return Object.freeze({kennung:e.kennung,originalQuelle:e.originalQuelle,kontext:e.kontext,pruefer:e.pruefer,bedeutungspruefung:true,original:Object.freeze({sprache:e.original.sprache,text:e.original.text,rolle:"Original"}),zwilling:Object.freeze({sprache:e.zwilling.sprache,text:e.zwilling.text,rolle:"Sinngemäße Übersetzung"})});
  }
  function ausAusgang(a){
    if(a?.status!=="GEPRUEFTER_ENTWURF"||a.versandFreigegeben!==false||!nichtLeer(a.rueckuebersetzungDeutsch)||!nichtLeer(a.begruendung))throw Error("LUECKE: Ausgangsprüfung");
    return karte({kennung:a.kennung,originalQuelle:a.originalQuelle,kontext:a.kontext,pruefer:a.pruefer,bedeutungspruefung:true,original:{sprache:"de",text:a.originalDeutsch},zwilling:{sprache:a.zielsprache,text:a.zieltext}});
  }
  function ansicht(e,betrachter){
    const k=karte(e), b=basis(betrachter);
    let oben=k.original,unten=k.zwilling;
    if(b===basis(k.zwilling.sprache)){oben=k.zwilling;unten=k.original;}
    return Object.freeze({kennung:k.kennung,originalQuelle:k.originalQuelle,oben,unten,betrachterSprache:b,passendeSprache:b===basis(oben.sprache)});
  }
  function spiegel(v){return Object.freeze({...v,oben:v.unten,unten:v.oben,betrachterSprache:basis(v.unten.sprache),passendeSprache:true})}
  function anzeigen(e,betrachter,doc){
    const v=ansicht(e,betrachter);
    for(const [id,p] of [["oben",v.oben],["unten",v.unten]]){
      const label=doc.getElementById(id+"-label"), t=doc.getElementById(id+"-text");
      label.textContent=p.sprache+" · "+p.rolle;t.textContent=p.text;t.lang=p.sprache;
    }
    doc.getElementById("status").textContent=v.passendeSprache?"Deine Sprache zuerst. Die Originalrolle bleibt erhalten.":"Keine passende Übersetzung vorhanden: Original zuerst.";
    return v;
  }
  return {karte,ausAusgang,ansicht,spiegel,anzeigen};
}
export const {karte,ausAusgang,ansicht,spiegel,anzeigen}=spiegelModul();
