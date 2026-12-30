from pathlib import Path
import re, sys, subprocess, tempfile
path=Path(sys.argv[1]); html=path.read_text(encoding="utf-8")
def once(old,new,label):
 global html
 n=html.count(old)
 if n!=1: raise SystemExit(f"{label}: esperaba 1 coincidencia; encontré {n}.")
 html=html.replace(old,new,1)

# Corrupt local storage is never silently replaced by an empty database.
once("let db=load(),cart=[],lastSavedSnapshot=JSON.stringify(db);",
     "let storageRecoveryRequired=false;let db=load(),cart=[],lastSavedSnapshot=JSON.stringify(db);","flag de recuperación")
a=html.find("function load(){"); b=html.find("\nfunction save(",a)
if a<0 or b<0: raise SystemExit("No se encontró load().")
block=html[a:b]
if "catch(e){return blank()}" not in block: raise SystemExit("No se encontró el catch de load().")
block=block.replace("catch(e){return blank()}","catch(e){storageRecoveryRequired=true;return blank()}",1)
html=html[:a]+block+html[b:]
a=html.find("function save(){"); b=html.find("\nfunction money",a)
if a<0 or b<0: raise SystemExit("No se encontró save().")
block=html[a:b].replace("function save(){","function save(forceRecovery=false){if(storageRecoveryRequired&&!forceRecovery){alert('El almacenamiento local está dañado o no se pudo leer. Para evitar sobrescribir información recuperable, importa un respaldo válido o restablece los datos de forma consciente.');return false}",1)
if "lastSavedSnapshot=serialized" not in block: raise SystemExit("No se encontró el guardado confirmado.")
block=block.replace("lastSavedSnapshot=serialized","lastSavedSnapshot=serialized;storageRecoveryRequired=false",1)
html=html[:a]+block+html[b:]

a=html.find("function importBackup(e){"); b=html.find("\nfunction exportBackup",a)
if a<0 or b<0: raise SystemExit("No se encontró importBackup().")
block=html[a:b]
if "if(!save())return;" not in block: raise SystemExit("No se encontró save() en importBackup.")
block=block.replace("if(!save())return;","if(!save(true))return;")
html=html[:a]+block+html[b:]
once("function exportBackup(){let data=",
     "function exportBackup(){if(storageRecoveryRequired)return alert('No se puede exportar un respaldo fiable: el almacenamiento local está dañado. Importa un respaldo válido antes de continuar.');let data=","exportación segura")
once("localStorage.removeItem(KEY);db=blank();cart=[];lastSavedSnapshot=JSON.stringify(db);renderAll()",
     "localStorage.removeItem(KEY);storageRecoveryRequired=false;db=blank();cart=[];lastSavedSnapshot=JSON.stringify(db);renderAll()","restablecimiento seguro")

# Cancellation must not recreate inventory for products that no longer exist.
a=html.find("function cancelSale(folio){"); b=html.find("\nfunction setCash",a)
if a<0 or b<0: raise SystemExit("No se encontró cancelSale().")
block=html[a:b]
guard="let s=db.sales.find(x=>+x.folio===+folio);if(!s||s.voided)return;"
if guard not in block: raise SystemExit("No se encontró la guarda inicial de cancelSale().")
strong="if(!Array.isArray(s.items)||!s.items.length||s.items.some(x=>!x||x.pid==null||!db.products.some(p=>String(p.id)===String(x.pid))||!Number.isFinite(Number(x.qty))||Number(x.qty)<=0))return alert('No se puede anular automáticamente: uno o más productos de esta venta ya no existen o tienen datos incompletos. No se modificó ningún saldo ni inventario. Revisa el historial y realiza la conciliación manual.');"
if strong not in block: block=block.replace(guard,guard+strong,1)
html=html[:a]+block+html[b:]

# Preserve entered values if a save fails.
for old,new in [
("buyQty.value='';buyTotal.value='';buySupplier.value='';if(!save())return;alert('Compra registrada.",
 "if(!save())return;buyQty.value='';buyTotal.value='';buySupplier.value='';alert('Compra registrada."),
("expenseDesc.value='';expenseAmount.value='';if(!save())return;alert('Gasto registrado",
 "if(!save())return;expenseDesc.value='';expenseAmount.value='';alert('Gasto registrado"),
("cashAmount.value='';cashDesc.value='';if(!save())return;alert('Ajuste de efectivo registrado.",
 "if(!save())return;cashAmount.value='';cashDesc.value='';alert('Ajuste de efectivo registrado."),
("document.getElementById('closeCounted').value='';document.getElementById('closeNote').value='';if(!save())return;alert('Cierre guardado.",
 "if(!save())return;document.getElementById('closeCounted').value='';document.getElementById('closeNote').value='';alert('Cierre guardado.")
]: once(old,new,"preservación de formulario")

# Add period selector and clear payment breakdown.
once('<section id="reports" class="hidden"><h1>Informes</h1>',
'''<section id="reports" class="hidden"><h1>Informes</h1>
<div class="panel" id="reportPeriodPanel"><h2>Período del informe</h2>
<label for="reportPeriod">Consultar</label><select id="reportPeriod" onchange="toggleReportDates();renderReports()">
<option value="all">Todo el historial</option><option value="today">Hoy</option><option value="week">Esta semana</option><option value="month">Mes actual</option><option value="custom">Período personalizado</option></select>
<div id="reportDateRange" class="formgrid hidden"><div><label for="reportFrom">Desde</label><input id="reportFrom" type="date" onchange="renderReports()"></div><div><label for="reportTo">Hasta</label><input id="reportTo" type="date" onchange="renderReports()"></div></div>
<p class="small muted" id="reportPeriodLabel">Se muestran todos los movimientos registrados.</p></div>''',"filtro de período")
once('<div class="row"><span>Transferencias registradas hoy (total)</span><b id="rTransferDayTotal">0 CUP</b></div>','<div class="row"><span>Transferencias del período (total)</span><b id="rTransferDayTotal">0 CUP</b></div>',"etiqueta de transferencias por período")
once('<div class="row"><span>Recargo incluido hoy (parte del total)</span><b id="rTransferDayFee">0 CUP</b></div>','<div class="row"><span>Recargos incluidos del período</span><b id="rTransferDayFee">0 CUP</b></div>',"etiqueta de recargos por período")
once('<div class="row"><span>Recargos Transfermóvil acumulados (separados)</span><b id="rTransferFees">0 CUP</b></div>','<div class="row"><span>Recargos Transfermóvil del período</span><b id="rTransferFees">0 CUP</b></div>',"etiqueta de recargos")
once('<div class="row"><span>Pagos por Transfermóvil</span><b id="rTransferSales">0 CUP</b></div>',
     '<div class="row"><span>Pagos por Transfermóvil</span><b id="rTransferSales">0 CUP</b></div><div class="row"><span>Pagos por Otro / medio externo</span><b id="rOtherSales">0 CUP</b></div><div class="row"><span>Compras de mercancía del período</span><b id="rPurchases">0 CUP</b></div>',
     "desglose de pagos")

a=html.find("function renderReports(){"); b=html.find("\nfunction importBackup",a)
if a<0 or b<0: raise SystemExit("No se encontró renderReports().")
report=r'''function toggleReportDates(){let p=document.getElementById('reportPeriod'),r=document.getElementById('reportDateRange');if(p&&r)r.classList.toggle('hidden',p.value!=='custom')}
function renderReports(){
 let now=new Date(),period=document.getElementById('reportPeriod')?.value||'all',from=null,to=null,label='Todo el historial';
 const dayStart=d=>{let x=new Date(d);x.setHours(0,0,0,0);return x.getTime()};
 const dayEnd=d=>{let x=new Date(d);x.setHours(23,59,59,999);return x.getTime()};
 if(period==='today'){from=dayStart(now);to=dayEnd(now);label='Hoy'}
 else if(period==='week'){let d=new Date(now);d.setDate(d.getDate()-((d.getDay()+6)%7));from=dayStart(d);to=dayEnd(now);label='Esta semana'}
 else if(period==='month'){from=dayStart(new Date(now.getFullYear(),now.getMonth(),1));to=dayEnd(now);label='Mes actual'}
 else if(period==='custom'){
  let a=document.getElementById('reportFrom')?.value,b=document.getElementById('reportTo')?.value;
  if(a)from=dayStart(new Date(a+'T00:00:00'));if(b)to=dayEnd(new Date(b+'T00:00:00'));
  if(from!==null&&to!==null&&from>to){label='Rango inválido: la fecha inicial es posterior a la final';from=1;to=0}
  else label=(a||'Inicio')+' — '+(b||'Hoy');
 }
 const inRange=x=>{let t=Number(x)||0;return (from===null||t>=from)&&(to===null||t<=to)};
 let allActiveSales=(db.sales||[]).filter(s=>!s.voided),sales=allActiveSales.filter(s=>inRange(s.ts));
 let allSalesByFolio=new Map(allActiveSales.map(s=>[String(s.folio),s]));
 let collections=(db.collections||[]).filter(x=>allSalesByFolio.has(String(x.folio))&&inRange(x.ts));
 let manualTransfers=(db.transfers||[]).filter(t=>!t.voided&&t.source==='manual'&&inRange(t.ts));
 let expenses=(db.expenses||[]).filter(x=>inRange(x.ts)),purchases=(db.purchases||[]).filter(x=>inRange(x.ts));
 let salesTotal=sales.reduce((a,s)=>a+Math.max(0,Number.isFinite(+s.subtotal)?+s.subtotal:((+s.total||0)-(+s.transferFee||0))),0);
 let cost=sales.reduce((a,s)=>a+(s.items||[]).reduce((b,x)=>b+(+x.qty||0)*(+x.cost||0),0),0);
 let cashSales=sales.filter(s=>!s.fiado&&s.pay==='Efectivo').reduce((a,s)=>a+(+s.paid||0),0)+collections.filter(x=>x.pay==='Efectivo').reduce((a,x)=>a+(+x.amount||0),0);
 let transferSales=sales.filter(s=>!s.fiado&&s.pay==='Transfermóvil').reduce((a,s)=>a+(+s.paid||0),0)+collections.filter(x=>x.pay==='Transfermóvil').reduce((a,x)=>a+(+x.amount||0),0)+manualTransfers.reduce((a,x)=>a+(+x.amount||0),0);
 let otherSales=sales.filter(s=>!s.fiado&&s.pay==='Otro').reduce((a,s)=>a+(+s.paid||0),0)+collections.filter(x=>x.pay==='Otro').reduce((a,x)=>a+(+x.amount||0),0);
 let revenue=cashSales+transferSales+otherSales;
 let receivable=sales.filter(s=>s.fiado).reduce((a,s)=>a+Math.max(0,(+s.total||0)-(+s.collected||0)),0);
 let collectionFees=collections.reduce((a,x)=>a+(+x.transferFee||0),0),manualTransferFees=manualTransfers.reduce((a,x)=>a+(+x.transferFee||0),0);
 let gross=sales.reduce((a,s)=>a+(+s.profit||0),0)+collectionFees+manualTransferFees;
 let realizedNonFiadoProfit=sales.filter(s=>!s.fiado).reduce((a,s)=>a+(+s.profit||0),0);
 let realizedFiadoProfit=collections.reduce((a,x)=>{let s=allSalesByFolio.get(String(x.folio));if(!s||!s.fiado)return a;let base=Math.max(0,+s.profit||0),principal=Math.max(0,Number.isFinite(+x.principalAmount)?+x.principalAmount:(+x.amount||0));return a+((+s.total||0)>0?base*Math.min(principal,+s.total)/(+s.total||1):0)},0);
 let realizedSalesProfit=realizedNonFiadoProfit+realizedFiadoProfit;
 let collectedProfit=realizedSalesProfit+collectionFees+manualTransferFees;
 let expenseTotal=expenses.reduce((a,x)=>a+(+x.amount||0),0),purchaseTotal=purchases.reduce((a,x)=>a+(+x.total||0),0);
 rSalesTotal.textContent=money(salesTotal);rRevenue.textContent=money(revenue);rReceivable.textContent=money(receivable);rCost.textContent=money(cost);rGross.textContent=money(gross);rExpenses.textContent=money(expenseTotal);rCollectedProfit.textContent=money(collectedProfit);rNet.textContent=money(collectedProfit-expenseTotal);
 rCapital.textContent=money(db.capitalCUPTotal||0);rCapitalAvailable.textContent=money(db.capitalCUP||0);rRecovered.textContent=money(db.recoveredCUP||0);rReserve.textContent=money(db.profitReserve||0);rCash.textContent=money(db.cash||0);
 if(document.getElementById('rDigital'))document.getElementById('rDigital').textContent=money(db.digitalCUP||0);
 rCashSales.textContent=money(cashSales);rTransferSales.textContent=money(transferSales);document.getElementById('rOtherSales').textContent=money(otherSales);document.getElementById('rPurchases').textContent=money(purchaseTotal);
 document.getElementById('rVoids').textContent=(db.sales||[]).filter(s=>s.voided&&inRange(s.ts)).length;
 let fees=manualTransferFees+sales.reduce((a,s)=>a+(+s.transferFee||0),0)+collectionFees;
 if(document.getElementById('rTransferDayTotal'))document.getElementById('rTransferDayTotal').textContent=money(transferSales);
 if(document.getElementById('rTransferDayFee'))document.getElementById('rTransferDayFee').textContent=money(fees);
 if(document.getElementById('rTransferFees'))document.getElementById('rTransferFees').textContent=money(fees);
 let status=document.getElementById('reportPeriodLabel');if(status)status.textContent='Período: '+label+'. Los saldos de caja, capital y fondos disponibles muestran el estado actual.';
}
'''
html=html[:a]+report+html[b:]

# Confirm offline precache and parse the built app's inline JS.
sw_path=path.parent/"sw.js"
if not sw_path.exists(): raise SystemExit("Falta sw.js.")
sw=sw_path.read_text(encoding="utf-8")
missing=[x for x in ["visual-theme.css","dashboard-layout.css","dashboard-layout.js","delete-controls.js","dona-loly-logo.webp"] if x not in sw]
if missing: raise SystemExit("Recursos no precargados: "+", ".join(missing))
scripts=re.findall(r"<script(?:\s[^>]*)?>([\s\S]*?)</script\s*>",html,flags=re.I)
inline="\n;\n".join(x for x in scripts if x.strip())
if not inline: raise SystemExit("No se encontró JS inline.")
with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8",delete=False) as f:
 f.write(inline); temp=f.name
try:
 check=subprocess.run(["node","--check",temp],capture_output=True,text=True)
 if check.returncode: raise SystemExit("Error de sintaxis JS:\n"+check.stderr)
finally: Path(temp).unlink(missing_ok=True)
for needle in ["function toggleReportDates()","id=\"reportPeriod\"","id=\"rOtherSales\"","storageRecoveryRequired=true","save(forceRecovery=false)","uno o más productos de esta venta ya no existen","if(!save())return;buyQty.value=''","if(!save())return;expenseDesc.value=''"]:
 if needle not in html: raise SystemExit("Falta validación final: "+needle)
path.write_text(html,encoding="utf-8")
print("Auditoría de construcción aprobada: sintaxis, informes por período, pagos Otro, protección de almacenamiento, cancelación y formularios.")
