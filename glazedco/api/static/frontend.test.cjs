// Run without a server or extra dependencies: node --test glazedco/api/static/frontend.test.cjs
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

function frontend() {
  const element = {addEventListener() {}};
  const document = {getElementById: () => element, addEventListener() {}};
  const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/\nstartDashboard\(\);/, '');
  const context = vm.createContext({document, Intl, AbortController, setTimeout, clearTimeout});
  vm.runInContext(script, context);
  return expression => vm.runInContext(expression, context);
}

test('replenishment metric uses the dated plan even when there are no orders for today', async () => {
  const run = frontend();
  run("var view={innerHTML:''},detail;content=()=>view;clickable=(_,value)=>{detail=value;};run=async(_,loader,render)=>render({alerts:[],orders:[{sku:'P1',store_id:'S1',cantidad:12,fecha_pedido:'2026-10-01'},{sku:'P2',store_id:'S1',cantidad:8,fecha_pedido:'2026-10-15'}],summary:{fecha_corte_alertas:'2026-09-30'}})");
  await run('loadRisk()');
  assert.match(run('view.innerHTML'), /Unidades recomendadas para reponer/);
  assert.match(run('view.innerHTML'), /20 unidades/);
  assert.doesNotMatch(run('loadRisk.toString()'), /today\(/);
  assert.match(run('view.innerHTML'), /Plan al 30 sep 2026/);
});

test('card context preserves zeros, missing values and complete metrics within request limits', () => {
  const run=frontend();
  run("var snapshot={scope:'S1',scopeName:'Centro',data:{title:'Margen bruto',rows:[['Margen bruto','$0'],['Porcentaje','No disponible'],['Fecha','30 sep 2026','Registrado']],what:'Datos parciales',impact:'Estimación',action:''}};");
  const context=run('detailContext(snapshot)');
  assert.match(context,/Sucursal seleccionada: Centro \(S1\)/);
  assert.match(context,/Margen bruto: \$0/);
  assert.match(context,/Porcentaje: No disponible/);
  assert.match(context,/30 sep 2026 \[Registrado\]/);
  const payload=run("chatPayload('¿Qué significa?',detailContext(snapshot),[{question:'Anterior',answer:'Respuesta anterior'}])");
  assert.match(payload,/Respuesta anterior/);
  assert.ok(payload.length<=4000);
  assert.throws(()=>run("chatPayload('x'.repeat(4000),detailContext(snapshot),[])"),/demasiado larga/);
  run("snapshot.data.rows.push(['Dato muy largo','x'.repeat(5000)]);");
  assert.match(run('detailContext(snapshot)'),/Contexto parcial: 1 campos/);
  assert.ok(run('detailContext(snapshot).length')<2500);
});

test('missing recommendations do not display a false zero', async () => {
  const run = frontend();
  run("var view={innerHTML:''};content=()=>view;clickable=()=>{};run=async(_,loader,render)=>render({alerts:[],orders:[],summary:{fecha_corte_alertas:'2026-09-30'}})");
  await run('loadRisk()');
  assert.match(run('view.innerHTML'), /Sin recomendaciones disponibles/);
  assert.doesNotMatch(run('view.innerHTML'), /0 unidades|Para hoy/);
});

test('zero recommended units keep the alert and its reason visible in the detail', async () => {
  const run = frontend();
  run("var view={innerHTML:''},detail;content=()=>view;clickable=(_,value)=>{detail=value;};run=async(_,loader,render)=>render({alerts:[{tipo:'quiebre_stock',severidad:'alta'}],orders:[{sku:'P1',store_id:'S1',cantidad:0,motivo:'Fuera de presupuesto'}],summary:{fecha_corte_alertas:'2026-09-30'}})");
  await run('loadRisk()');
  assert.match(run('view.innerHTML'), /Sin pedido sugerido/);
  assert.match(run('view.innerHTML'), /Requiere atención/);
  assert.match(run('renderReplenishment(detail.replenishment)'), /Ver detalle técnico.*Fuera de presupuesto/s);
});

test('all replenishment reasons use structured fields and hide technical prose', () => {
  const run = frontend();
  for (const [reason, expected] of [['sin_demanda','No se espera'],['exceso','18 semanas'],['presupuesto','presupuesto'],['no_evaluable','faltan datos'],['cubierto','pedidos en camino'],['desconocido','No hace falta pedir']]) {
    const row={cantidad:0,razon_pedido:reason,cobertura_semanas:18.2,unidades_en_camino:2,motivo:'ROP=36.5 SS=0 LT=2 coef=0.1'};
    const text=run(`orderMessage(${JSON.stringify(row)})`);
    assert.match(text,new RegExp(expected));
    assert.doesNotMatch(text,/ROP|SS=|LT=|coef/);
  }
  const row={cantidad:30,fecha_pedido:'2026-10-01',plazo_entrega_dias:2,vida_util_dias:3,vida_util_limita:true,costo_confiable:false,sin_historial_suficiente:true,cierre_al_corte:true};
  const text=run(`orderMessage(${JSON.stringify(row)})`);
  assert.match(text,/Pedir 30 unidades antes del 1 oct 2026/);
  for(const word of ['2 días','3 días','costo','historial','cierre'])assert.ok(text.includes(word));
});

test('replenishment keeps names, groups zero orders closed and preserves values for three stores', () => {
  const run=frontend();
  for(const [store,quantity] of [['S1',30],['S2',12],['S3',1]]) {
    const rows=[{sku:'B',store_id:store,product_name:'Pan',cantidad:0,motivo:'SS=0'}, {sku:'A',store_id:store,product_name:'Dona',store_name:'Centro',cantidad:quantity,fecha_pedido:'2026-10-01',fecha_corte:'2026-09-30',motivo:'ROP=36.5'}];
    run(`var original=${JSON.stringify(rows)},before=JSON.stringify(original);`);
    const html=run('renderReplenishment(original)');
    assert.equal(run('JSON.stringify(original)'),run('before'));
    assert.match(html, /<strong>Dona<\/strong>/);
    assert.match(html, /<details class="replenishment-zero"><summary>No necesitan pedido \(1 productos\)/);
    assert.doesNotMatch(html, /<details[^>]*\bopen\b/);
    assert.ok(html.indexOf('Dona')<html.indexOf('Pan'));
    assert.doesNotMatch(html.replace(/<details class="small">[\s\S]*?<\/details>/g,''),/ROP|SS=|LT=|coef/);
  }
  assert.match(run('renderReplenishment([])'),/No hay productos para pedir en esta sucursal/);
});

test('missing names keep escaped, visible identifiers; supplied names take priority', () => {
  const run = frontend();
  assert.match(run("productHTML({sku:'P<01'})"), /Producto sin nombre.*<small.*Código: P&lt;01/s);
  assert.match(run("productHTML({sku:'P1',product_name:'Dona <glaseada>'})"), /Dona &lt;glaseada&gt;/);
  run("rememberNames([{sku:'P1',product_name:'Dona'},{sku:'P1'}])");
  assert.equal(run("productName({sku:'P1'})"), 'Dona');
  assert.match(run("productHTML({product_id:0})"), /Código: 0/);
  assert.match(run("branchHTML({store_id:'S1'})"), /Sucursal sin nombre.*Código: S1/s);
});

test('branch choices disambiguate duplicate names while keeping IDs out of primary labels', () => {
  const run = frontend();
  run("rememberNames([{store_id:'S1',store_name:'Centro'},{store_id:'S2',store_name:'Centro'},{store_id:'S3',store_name:'Norte'}])");
  assert.equal(run("branchName('S1')"), 'Centro');
  assert.equal(run("branchOption('S1')"), 'Centro (S1)');
  assert.equal(run("branchOption('S3')"), 'Norte');
});

test('evidence labels, units, dates, zero and null values remain understandable', () => {
  const run = frontend();
  assert.equal(run("fieldLabel('/hechos_tendencias/0/margen/cogs')"), 'Costo de los productos vendidos');
  assert.equal(run("fieldLabel('/new/internal_field')"), 'Dato adicional');
  assert.equal(run("dateLabel('2026-10-12')"), '12 oct 2026');
  assert.equal(run("dateLabel(null)"), 'No disponible');
  assert.equal(run("percent(null)"), 'No disponible');
  assert.equal(run("percent(0)"), '0 %');
  assert.equal(run("money(1234.5)"), '$1,234.50');
  assert.equal(run("evidenceValue('/margen/cobertura_ingresos_pct',75)"), '75 %');
  assert.equal(run("evidenceValue('/margen/cogs',20)"), '$20.00');
  assert.equal(run("displayText('default_config')"), 'Valores de referencia por falta de datos');
  assert.equal(run("displayText('total_footfall')"), 'Visitas a la tienda');
  assert.equal(run("displayText('Fuente https://example.com/page')"), 'Fuente https://example.com/page');
});

test('identifiers in prose match whole codes and are not interpreted as regular expressions', () => {
  const run = frontend();
  run("rememberNames([{sku:'P.1',product_name:'Dona'},{store_id:'S1',store_name:'Centro'}])");
  assert.equal(run("displayText('P.1 en S1; PX1 en S10')"), 'Dona en Centro; PX1 en S10');
  assert.equal(run("displayText('Producto sin nombre (código: P.1)')"), 'Producto sin nombre (código: P.1)');
});

test('parallel catalog requests share one unfiltered call; failed loads can retry', async () => {
  const run = frontend();
  run("var calls=0; all=async(path,ctx,params,filtered)=>{calls++;if(filtered!==false)throw Error('filtered');return [{store_id:'S1',store_name:'Centro'}];}");
  await run("Promise.all([branchCatalog({scope:'S1'}),branchCatalog({scope:'S2'})])");
  assert.equal(run('calls'), 1);
  assert.equal(run("branchName('S1')"), 'Centro');
  run("branchCatalogPromise=null;all=async()=>{calls++;throw Error('unavailable');}");
  await assert.rejects(run('branchCatalog({})'), /unavailable/);
  run("all=async()=>{calls++;return [];}");
  await run('branchCatalog({})');
  assert.equal(run('calls'), 3);
});

// Explicit fictional fixtures for layout and interaction checks; never production data.
test('responsive layout, visible codes, evidence and branch selection', {skip: !process.env.PLAYWRIGHT_MODULE}, async () => {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE);
  const browser = await chromium.launch({channel: 'msedge', headless: true});
  try {
    const page = await browser.newPage();
    const errors = [];
    let catalogCalls = 0;
    const chatRequests=[];
    page.on('pageerror', error => errors.push(error.message));
    const margin = {margen_bruto_porcentaje: 60, margen_bruto_monto: 60, cobertura_ingresos_pct: 100, ingresos_netos_total: 100, ingresos_base_margen: 100, cogs: 40};
    const order = {sku: 'PRUEBA-1', product_name:'Producto de prueba con nombre largo', store_id: 'S1', cantidad: 12, fecha_pedido: '2026-10-12', fecha_corte:'2026-09-30', riesgo_quiebre: 'alto', motivo: 'Ejemplo de prueba', fuente_desviacion: 'default_config'};
    const alert = {...order, tipo: 'quiebre_stock', severidad: 'alta', fecha_corte: '2026-09-30', estado: 'abierta', impacto: {impacto_usd_estimado: 10, metodo: 'Estimación de prueba'}};
    const forecast = {objetivo: 'Ventas registradas', semanas: ['05','12','19','26'].map(day => ({semana: `2026-10-${day}`, unidades: 10})), comparacion: {fecha_corte: '2026-09-30', semanas_anteriores: [], unidades_reales_4_semanas: 30, unidades_pronosticadas_4_semanas: 40, variacion_porcentual: 100/3}};
    const stores = [{store_id:'S1',store_name:'Sucursal de prueba con un nombre largo para comprobar el espacio disponible'},{store_id:'S2',store_name:'Norte'}];
    const pageOf = items => ({items,total:items.length});
    const bodies = {
      '/api/estado': {listo:true}, '/api/margen': {margen:margin},
      '/api/dashboard/resumen': {alertas_abiertas:1,fecha_corte_alertas:'2026-09-30'},
      '/api/pronostico/semanal': forecast, '/api/alertas': pageOf([alert]),
      '/api/anomalias': pageOf([{...order,tipo:'pico',metrica:'units_sold',unidad:'unidades',fecha:'2026-09-29',duracion_dias:1}]),
      '/api/reabastecimiento': pageOf([order,{...order,sku:'PRUEBA-2',product_name:'Pan de prueba',cantidad:0,razon_pedido:'sin_demanda',motivo:'SS=0 coef=0.1'}]), '/api/sucursales':pageOf(stores),
      '/api/tendencias/estrategias': {estrategias:[{hashtag:'#prueba',hecho:0,propuesta:'Idea de prueba',efecto_margen:'Sin efecto demostrado',evidencia_verificada:{'/hashtag':'#prueba','/margen/monto':60}}],hechos:{hechos_tendencias:[{hashtag:'#prueba',categoria:'Donas'}]},sin_relacion_con_catalogo:[],aviso:'Datos de prueba'},
      '/api/asistente': {respuesta:'Ejemplo: total_footfall'},
    };
    const html = fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
    await page.route('http://dashboard.test/**', route => {
      const url = new URL(route.request().url());
      if(url.pathname==='/')return route.fulfill({contentType:'text/html',body:html});
      if(url.pathname==='/api/sucursales')catalogCalls++;
      if(url.pathname==='/api/asistente')chatRequests.push({body:route.request().postDataJSON(),scope:url.searchParams.get('sucursal')});
      assert.ok(bodies[url.pathname], `Unexpected endpoint ${url.pathname}`);
      return route.fulfill({contentType:'application/json',body:JSON.stringify(bodies[url.pathname])});
    });
    await page.goto('http://dashboard.test/');
    await page.locator('#orders .order-row').first().waitFor();
    assert.match(await page.locator('#orders').innerText(),/Producto de prueba con nombre largo\nCódigo: PRUEBA-1/);
    assert.equal(await page.locator('#orders .replenishment-zero').getAttribute('open'),null);
    assert.equal(await page.locator('#scope').innerText(),'Todas las sucursales');
    for(const width of [1440,390,320]) {
      await page.setViewportSize({width,height:1000});
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`page overflow at ${width}px`);
      if(process.env.FRONTEND_SCREENSHOTS)await page.screenshot({path:path.join(process.env.FRONTEND_SCREENSHOTS,`glazedco-${width}.png`),fullPage:true});
    }
    assert.doesNotMatch(await page.locator('#orders').innerText(),/ROP|SS=|LT=|coef/);
    await page.locator('#orders details summary').first().click();
    assert.match(await page.locator('#orders').innerText(),/Motivo original: Ejemplo de prueba/);
    await page.locator('#risk').click();
    assert.match(await page.locator('#action').innerText(),/Producto de prueba con nombre largo/);
    assert.doesNotMatch(await page.locator('#action').innerText(),/ROP|SS=|LT=|coef/);
    await page.locator('#close').click();
    await page.locator('#switcher summary').click();
    await page.locator('#branches').selectOption('S1');
    assert.equal(await page.locator('#scope').innerText(),stores[0].store_name);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'long branch name overflow');
    await page.locator('#switcher summary').click();
    await page.locator('#search').fill('S2');
    await page.waitForFunction(()=>document.querySelector('#branches-state').textContent==='1 sucursales encontradas');
    assert.equal(await page.locator('#branches option[value="S2"]').innerText(),'Norte');
    assert.equal(catalogCalls,1);
    await page.locator('#switcher summary').click();
    await page.locator('#trends-button').click();
    await page.locator('.strategy-card').waitFor();
    assert.doesNotMatch(await page.locator('.strategy-card').innerText(),/\/hashtag|\/margen\/monto/);
    await page.locator('.strategy-card').click();
    assert.match(await page.locator('#evidence').innerText(),/Tema del momento/);
    await page.locator('#close').click();
    assert.equal(await page.getByText('Panorama comercial · del dato a la próxima decisión', {exact:true}).count(),0);
    for(const width of [1440,390,320]) {
      await page.setViewportSize({width,height:1000});
      for(const view of ['forecast-view','conversations-view','strategies-view']) {
        await page.locator(`.side-nav [data-view="${view}"]`).click();
        assert.equal(await page.locator(`#${view}`).isVisible(),true);
        assert.equal(await page.locator('#dashboard-view').isVisible(),false);
        assert.equal(await page.locator('.side-nav [aria-current="page"]').count(),1);
        assert.equal(await page.locator(`#${view} h2`).evaluate(el=>el===document.activeElement),true);
        assert.match(await page.locator(`#${view}`).innerText(),/Próximamente/);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${view} overflow at ${width}px`);
      }
      await page.locator('.side-nav [data-view="dashboard-view"]').click();
      assert.equal(await page.locator('#scope').innerText(),stores[0].store_name);
    }
    await page.emulateMedia({reducedMotion:'reduce'});
    for(const width of [1440,390,320]) {
      await page.setViewportSize({width,height:1000});
      await page.locator('#margin').click();
      const modal=page.locator('#drawer'),bounds=await modal.boundingBox();
      assert.ok(Math.abs(bounds.x+bounds.width/2-width/2)<2,'detail centered horizontally');
      assert.ok(Math.abs(bounds.y+bounds.height/2-500)<2,'detail centered vertically');
      assert.ok(bounds.x>=0&&bounds.y>=0&&bounds.height<=1000,'detail inside viewport');
      assert.ok(bounds.width<=600&&bounds.height<=800,'compact card dimensions');
      const askBounds=await page.locator('#ask-detail').boundingBox();
      assert.ok(askBounds.y>=bounds.y&&askBounds.y+askBounds.height<=bounds.y+bounds.height,'context button visible without scrolling');
      assert.match(await page.locator('#veil').evaluate(el=>getComputedStyle(el).backdropFilter),/blur\(12px\)/);
      assert.equal(await modal.evaluate(el=>getComputedStyle(el).animationName),'none');
      assert.equal(await page.locator('#page').evaluate(el=>el.inert),true);
      if(process.env.FRONTEND_SCREENSHOTS)await page.screenshot({path:path.join(process.env.FRONTEND_SCREENSHOTS,`glazedco-modal-${width}.png`)});
      await page.keyboard.press('Escape');
      assert.equal(await modal.isVisible(),false);
      assert.equal(await page.locator('#margin').evaluate(el=>el===document.activeElement),true);
      await page.keyboard.press('Enter');
      assert.equal(await modal.isVisible(),true);
      await page.locator('#veil').click({position:{x:2,y:2}});
      assert.equal(await modal.isVisible(),false);
    }
    assert.equal(await page.locator('#assistant-toggle').evaluate(el=>getComputedStyle(el).animationName),'none');
    await page.emulateMedia({reducedMotion:'no-preference'});
    assert.equal(await page.locator('#assistant-toggle').evaluate(el=>getComputedStyle(el).animationName),'assistant-glow');
    await page.locator('#assistant-toggle').click();
    assert.equal(await page.locator('#chat-welcome').isVisible(),true);
    for(const width of [1440,390,320]) {
      await page.setViewportSize({width,height:900});
      const box=await page.locator('#chat').boundingBox(),send=await page.locator('#chat-send').boundingBox();
      assert.ok(box.x>=0&&box.x+box.width<=width&&box.y>=0&&box.y+box.height<=900);
      assert.ok(send.y>=box.y&&send.y+send.height<=box.y+box.height,'composer remains visible');
      if(process.env.FRONTEND_SCREENSHOTS)await page.screenshot({path:path.join(process.env.FRONTEND_SCREENSHOTS,`glazedco-chat-${width}.png`)});
    }
    await page.locator('.chat-suggestion').first().click();
    assert.match(await page.locator('#question').inputValue(),/margen bruto/);
    assert.equal(chatRequests.length,0,'suggestions prepare a draft');
    await page.locator('#chat-new').click();
    assert.equal(await page.locator('#question').inputValue(),'');
    await page.locator('#chat-close').click();
    await page.locator('#margin').click();
    await page.locator('#ask-detail').click();
    await page.locator('#chat-history .chat-turn.assistant').waitFor();
    assert.equal(await page.locator('#drawer').isVisible(),false);
    assert.equal(await page.locator('#chat').isVisible(),true);
    assert.equal(chatRequests.length,1);
    assert.equal(chatRequests[0].scope,'S1');
    assert.match(chatRequests[0].body.pregunta,/Tarjeta: Margen bruto/);
    assert.match(chatRequests[0].body.pregunta,/Margen bruto: \$60/);
    assert.match(chatRequests[0].body.pregunta,/60 %/);
    await page.locator('#question').fill('¿Cómo puedo mejorar este margen?');
    await page.locator('#chat-send').click();
    await page.waitForFunction(()=>document.querySelectorAll('#chat-history .assistant').length===2);
    assert.match(chatRequests[1].body.pregunta,/Tarjeta: Margen bruto/);
    assert.match(chatRequests[1].body.pregunta,/Conversación reciente:/);
    assert.ok(chatRequests[1].body.pregunta.length<=4000);
    assert.equal(await page.locator('#chat-welcome').isVisible(),false);
    if(process.env.FRONTEND_SCREENSHOTS)await page.screenshot({path:path.join(process.env.FRONTEND_SCREENSHOTS,'glazedco-chat-conversation.png')});
    await page.locator('#chat-close').click();
    await page.locator('#switcher summary').click();
    await page.locator('#branches').selectOption('S2');
    await page.locator('#assistant-toggle').click();
    assert.equal(await page.locator('#chat-context').isVisible(),false);
    assert.equal(await page.locator('#chat-history').innerText(),'');
    await page.locator('#chat-close').click();
    await page.locator('#forecast[aria-busy="false"]').click();
    await page.locator('#ask-detail').click();
    await page.locator('#chat-history .assistant').waitFor();
    assert.equal(chatRequests.at(-1).scope,'S2');
    assert.match(chatRequests.at(-1).body.pregunta,/Tarjeta: Ventas esperadas/);
    assert.doesNotMatch(chatRequests.at(-1).body.pregunta,/Tarjeta: Margen bruto/);
    await page.locator('#chat-close').click();
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.locator('.side-nav [data-view="conversations-view"]').click();
    assert.equal(await page.locator('#conversations-view').evaluate(el=>getComputedStyle(el).animationName),'none');
    assert.match(await page.locator('#conversations-view').innerText(),/no se guardan/);
    assert.deepEqual(errors,[]);
  } finally { await browser.close(); }
});
