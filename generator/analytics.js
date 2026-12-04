(function(){
  var DL=/\.(csv|json|zip|geojson|xlsx|pdf)(\?|#|$)/i;
  document.addEventListener("click", function(e){
    var a=e.target.closest && e.target.closest("a[href]");
    if(!a) return;
    var href=a.getAttribute("href");
    if(!href || href.charAt(0)==="#" || href.slice(0,7)==="mailto:" || href.slice(0,11)==="javascript:") return;
    var abs; try{ abs=new URL(href, location.href); }catch(err){ return; }
    var outbound=abs.host && abs.host!==location.host;
    var download=a.hasAttribute("download") || DL.test(abs.pathname);
    if(!outbound && !download) return;
    if(a.getAttribute("data-goatcounter-click")) return;
    var path=download ? ("download:"+decodeURIComponent(abs.pathname.split("/").pop()||abs.pathname)) : ("outbound:"+abs.host+abs.pathname);
    if(window.goatcounter && goatcounter.count){
      goatcounter.count({path:path, title:(a.textContent||"").trim()||path, event:true});
    }
  }, true);
})();
