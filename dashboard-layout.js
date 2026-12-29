/* Inventario Doña Loly — estructura visual del panel. No realiza operaciones de negocio. */
(() => {
 function buildDashboardLayout(){
  const header=document.querySelector('body > header'),main=document.querySelector('body > main'),mobileNav=document.querySelector('body > nav.tabs');
  if(!header||!main||!mobileNav||document.getElementById('dlDesktopSidebar'))return;
  header.classList.add('dl-topbar');main.classList.add('dl-main');
  const sidebar=document.createElement('aside');sidebar.id='dlDesktopSidebar';sidebar.className='dl-sidebar';
  sidebar.innerHTML='<div class="dl-sidebar-label">MENÚ PRINCIPAL</div><div class="dl-sidebar-business">Gestión del negocio</div>';
  const desktopNav=mobileNav.cloneNode(true);desktopNav.classList.remove('tabs');desktopNav.classList.add('dl-side-nav');desktopNav.setAttribute('aria-label','Navegación principal');sidebar.appendChild(desktopNav);
  const foot=document.createElement('div');foot.className='dl-sidebar-foot';foot.textContent='GESTIÓN LOCAL · DATOS EN ESTE DISPOSITIVO';sidebar.appendChild(foot);header.insertAdjacentElement('afterend',sidebar);
  function syncNav(button){window.setTimeout(()=>desktopNav.querySelectorAll('button[data-tab]').forEach(item=>item.classList.toggle('active',item.dataset.tab===button.dataset.tab)),0)}
  [desktopNav,mobileNav].forEach(nav=>nav.addEventListener('click',e=>{const b=e.target.closest('button[data-tab]');if(b)syncNav(b)}));
  const home=document.getElementById('home');
  // Menú móvil «Más»: panel flotante fuera de la barra para evitar recortes.
  if(mobileNav){
   const all=[...mobileNav.querySelectorAll('button[data-tab]')];
   const keep=new Set(['home','products','sales','cash']);
   const hidden=all.filter(b=>!keep.has(b.dataset.tab));
   hidden.forEach(b=>b.classList.add('dl-hidden-tab'));
   if(hidden.length){
    const more=document.createElement('button');more.type='button';more.className='dl-more-trigger';more.setAttribute('aria-label','Más secciones');more.setAttribute('aria-expanded','false');more.innerHTML='<span aria-hidden="true">•••</span><span>Más</span>';
    const menu=document.createElement('div');menu.className='dl-mobile-more-menu';menu.setAttribute('role','menu');
    hidden.forEach(original=>{
     const item=document.createElement('button');item.type='button';item.setAttribute('role','menuitem');item.textContent=original.textContent.trim();
     item.addEventListener('click',()=>{menu.classList.remove('open');more.setAttribute('aria-expanded','false');original.click()});
     menu.appendChild(item);
    });
    more.addEventListener('click',e=>{e.stopPropagation();const open=!menu.classList.contains('open');menu.classList.toggle('open',open);more.setAttribute('aria-expanded',String(open))});
    mobileNav.appendChild(more);document.body.appendChild(menu);
    document.addEventListener('click',e=>{if(!menu.contains(e.target)&&!more.contains(e.target)){menu.classList.remove('open');more.setAttribute('aria-expanded','false')}});
   }
  }

  if(home){
   const heading=home.querySelector('h1');
   if(heading){const hero=document.createElement('div');hero.className='dl-dashboard-hero';const copy=document.createElement('div');copy.className='dl-hero-copy';const eyebrow=document.createElement('div');eyebrow.className='dl-eyebrow';eyebrow.textContent='CENTRO DE CONTROL';const subtitle=document.createElement('p');subtitle.className='dl-hero-subtitle';subtitle.textContent='Una vista clara de las operaciones y el estado de tu negocio.';copy.append(eyebrow,heading,subtitle);const mark=document.createElement('div');mark.className='dl-hero-mark';mark.setAttribute('aria-hidden','true');mark.innerHTML='<img src="dona-loly-logo.webp" alt="Logotipo de Mercadito Doña Loly">';hero.append(copy,mark);home.insertBefore(hero,home.firstChild)}
   const shortcuts=document.createElement('div');shortcuts.className='dl-shortcuts panel';
   shortcuts.innerHTML='<div class="dl-shortcuts-head"><div class="dl-eyebrow">ACCESO DIRECTO</div><h2>Operaciones frecuentes</h2><p class="muted small">Entra rápidamente a las tareas principales.</p></div><div class="dl-shortcut-grid"><button type="button" data-go="sales"><span class="dl-shortcut-icon">＋</span><span><b>Nueva venta</b><small>Registrar una operación</small></span><span class="dl-arrow">›</span></button><button type="button" data-go="products"><span class="dl-shortcut-icon">▦</span><span><b>Inventario</b><small>Consultar productos</small></span><span class="dl-arrow">›</span></button><button type="button" data-go="purchases"><span class="dl-shortcut-icon">▣</span><span><b>Registrar compra</b><small>Actualizar mercancía</small></span><span class="dl-arrow">›</span></button><button type="button" data-go="reports"><span class="dl-shortcut-icon">▤</span><span><b>Ver informes</b><small>Revisar resultados</small></span><span class="dl-arrow">›</span></button></div>';
   const panel=home.querySelector('#dataState')?.closest('.panel');if(panel)panel.insertAdjacentElement('afterend',shortcuts);else home.appendChild(shortcuts);
   shortcuts.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>mobileNav.querySelector('button[data-tab="'+b.dataset.go+'"]')?.click()));
  }
  document.querySelectorAll('main > section').forEach(section=>{const h=section.querySelector(':scope > h1');if(h&&section.id!=='home')h.classList.add('dl-section-title')});
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',buildDashboardLayout,{once:true});else buildDashboardLayout();
})();