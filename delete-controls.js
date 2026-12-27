/* Controles de corrección segura — Inventario Doña Loly */
(function(){
  if(typeof db==='undefined' || window.__dlDeleteControlsLoaded) return;
  window.__dlDeleteControlsLoaded=true;
  const oldRenderProducts=window.renderProducts;
  window.renderProducts=function(){
    oldRenderProducts();
    const q=(document.getElementById('productSearch')?.value||'').toLowerCase();
    const rows=db.products.filter(p=>p.name.toLowerCase().includes(q)||String(p.cat||'').toLowerCase().includes(q));
    const cards=[...document.querySelectorAll('#productList .item')];
    cards.forEach((card,i)=>{
      const p=rows[i]; if(!p) return;
      const b=document.createElement('button'); b.type='button'; b.className='danger'; b.textContent='Eliminar producto';
      b.style.marginTop='8px'; b.onclick=()=>deleteCatalogProduct(p.id); card.appendChild(b);
    });
  };
  window.deleteCatalogProduct=function(id){
    const p=db.products.find(x=>String(x.id)===String(id)); if(!p)return;
    const usedInSales=(db.sales||[]).some(s=>(s.items||[]).some(i=>String(i.pid??i.id)===String(id)));
    const usedInPurchases=(db.purchases||[]).some(x=>String(x.pid)===String(id));
    const linked=db.products.some(x=>String(x.bundleParentId||'')===String(id)||String(x.bundleUnitId||'')===String(id));
    if(usedInSales||usedInPurchases||linked)return alert('No se puede eliminar: este producto está vinculado a ventas, compras o presentaciones. Se conserva para proteger el historial.');
    if((+db.stock[id]||0)!==0)return alert('No se puede eliminar: primero debe quedar en existencia cero. No se borrará mercancía del inventario.');
    if(!confirm('¿Eliminar el producto «'+p.name+'» del catálogo? Esta acción no afecta otros productos.'))return;
    db.products=db.products.filter(x=>x!==p); delete db.stock[id];
    if(!save())return; renderAll(); alert('Producto eliminado del catálogo.');
  };
  const oldPurchase=window.registerPurchase;
  if(typeof oldPurchase==='function'){
    window.registerPurchase=function(){
      const id=document.getElementById('buyProduct')?.value, p=db.products.find(x=>String(x.id)===String(id));
      const beforeQty=Number(db.stock[id]||0), beforeCost=Number(p?.cost||0);
      const beforeCount=(db.purchases||[]).length;
      oldPurchase();
      if((db.purchases||[]).length>beforeCount){
        const x=db.purchases[0];
        if(x && String(x.pid)===String(id)){
          x._safeUndo={beforeQty,beforeCost,afterQty:Number(db.stock[id]||0),afterCost:Number(p?.cost||0),ts:x.ts};
          save();
        }
      }
    };
  }
  const oldRenderPurchases=window.renderPurchases;
  window.renderPurchases=function(){
    oldRenderPurchases();
    const rows=(db.purchases||[]).slice(0,30),cards=[...document.querySelectorAll('#purchaseList .item')];
    cards.forEach((card,i)=>{
      const x=rows[i]; if(!x)return;
      const b=document.createElement('button'); b.type='button'; b.className='danger'; b.textContent=x._safeUndo?'Cancelar compra':'Corrección no disponible para compra antigua';
      b.disabled=!x._safeUndo; b.style.marginTop='8px';
      b.onclick=()=>cancelRecordedPurchase(x.ts); card.appendChild(b);
    });
  };
  window.cancelRecordedPurchase=function(ts){
    const x=(db.purchases||[]).find(v=>Number(v.ts)===Number(ts)); if(!x)return;
    const u=x._safeUndo, p=db.products.find(v=>String(v.id)===String(x.pid));
    if(!u||!p)return alert('Esta compra es anterior al control de corrección o no tiene datos suficientes. No se modificó nada.');
    if(Math.abs((+db.stock[x.pid]||0)-u.afterQty)>0.000001||Math.abs((+p.cost||0)-u.afterCost)>0.000001)
      return alert('No se puede cancelar automáticamente: el inventario o costo cambió después de esta compra. Se necesita una corrección manual conciliada.');
    if(!confirm('¿Cancelar la compra de '+x.name+'? Se revertirán exactamente el inventario, costo promedio y fondos registrados en esa compra.'))return;
    db.stock[x.pid]=u.beforeQty; p.cost=u.beforeCost;
    db[x.source]=(+db[x.source]||0)+(+x.total||0);
    if(x.pay==='Transfermóvil')db.digitalCUP=(+db.digitalCUP||0)+(+x.total||0); else db.cash=(+db.cash||0)+(+x.total||0);
    db.purchases=db.purchases.filter(v=>v!==x);
    db.moves=db.moves.filter(m=>!(Number(m.ts)===Number(x.ts)&&m.type==='purchase'&&Number(m.amount)===Number(x.total)));
    if(!save())return; renderAll(); alert('Compra cancelada y saldos/inventario revertidos.');
  };
  const oldRenderExpenses=window.renderExpenses;
  window.renderExpenses=function(){
    oldRenderExpenses();
    const rows=(db.expenses||[]).slice(0,30),cards=[...document.querySelectorAll('#expenseList .item')];
    cards.forEach((card,i)=>{
      const x=rows[i]; if(!x)return;
      const b=document.createElement('button'); b.type='button'; b.className='danger'; b.textContent='Cancelar gasto'; b.style.marginTop='8px';
      b.onclick=()=>cancelRecordedExpense(x.ts); card.appendChild(b);
    });
  };
  window.cancelRecordedExpense=function(ts){
    const x=(db.expenses||[]).find(v=>Number(v.ts)===Number(ts)); if(!x)return;
    const n=Number(x.amount)||0, pay=x.pay||'Efectivo';
    if(n<=0)return alert('Importe no válido; no se modificó nada.');
    if(!confirm('¿Cancelar el gasto «'+x.desc+'» por '+money(n)+'? Se devolverá a ganancias y al medio de pago registrado.'))return;
    db.profitReserve=(+db.profitReserve||0)+n;
    if(pay==='Transfermóvil')db.digitalCUP=(+db.digitalCUP||0)+n; else db.cash=(+db.cash||0)+n;
    db.expenses=db.expenses.filter(v=>v!==x);
    db.moves=db.moves.filter(m=>!(Number(m.ts)===Number(x.ts)&&Number(m.amount)===n&&(m.type==='expense'||m.type==='digital-expense')));
    if(!save())return; renderAll(); alert('Gasto cancelado. Los saldos fueron restituidos.');
  };
})();