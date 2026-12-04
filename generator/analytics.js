(function(){
  var DL=/\.(csv|json|zip|geojson|xlsx|pdf)(\?|#|$)/i;
  function liveHost(){ return location.hostname === "www.foodgapusa.com"; }
  function isTrackedLink(a){
    var href=a.getAttribute("href");
    if(!href || href.charAt(0)==="#" || href.slice(0,7)==="mailto:" || href.slice(0,11)==="javascript:") return null;
    var abs; try{ abs=new URL(href, location.href); }catch(err){ return null; }
    var outbound=abs.host && abs.host!==location.host;
    var download=a.hasAttribute("download") || DL.test(abs.pathname);
    if(!outbound && !download) return null;
    if(download) return "download:"+decodeURIComponent(abs.pathname.split("/").pop()||abs.pathname);
    return "outbound:"+abs.host+abs.pathname;
  }
  function tagLinks(){
    var links=document.querySelectorAll("a[href]");
    for(var i=0;i<links.length;i++){
      var a=links[i];
      if(a.getAttribute("data-goatcounter-click")) continue;
      var path=isTrackedLink(a);
      if(path) a.setAttribute("data-goatcounter-click", path);
    }
  }
  if(document.readyState==="loading") document.addEventListener("DOMContentLoaded", tagLinks);
  else tagLinks();
  document.addEventListener("click", function(e){
    var a=e.target.closest && e.target.closest("a[href]");
    if(!a) return;
    var path=a.getAttribute("data-goatcounter-click") || (isTrackedLink(a)||"");
    if(!path) return;
    if(!a.getAttribute("data-goatcounter-click")) a.setAttribute("data-goatcounter-click", path);
    // Host guard: never send events off the live hostname (preview, local, github.io).
    if(!liveHost()) return;
    if(window.goatcounter && goatcounter.count){
      // count.js also handles data-goatcounter-click when no_events is false;
      // this is a fallback for dynamically added links.
    }
  }, true);
})();
