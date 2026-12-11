"use strict";
const config = window.EDU_CONFIG;
const base = config.apiBase?.replace(/\/$/, "");
const content = document.querySelector("#content");
const colors = ["#24714e", "#94591a", "#ad303b"];
const classes = ["Low", "Medium", "High"];
const risk = {Low:"Bajo · Low", Medium:"Medio · Medium", High:"Alto · High"};
const panels = [
  ["Inicio","inicio","Vista general"], ["Analítica","explorar","Exploración de datos"], ["Analítica","segmentos","Análisis segmentado"],
  ["Machine Learning","arbol","Árbol de decisión"], ["Machine Learning","logistica","Regresión logística"],
  ["Machine Learning","simulador","Simulador académico"], ["Machine Learning","perfiles","Perfiles K-means"],
  ["Resultados","evaluacion","Evaluación de modelos"], ["Resultados","recomendaciones","Recomendaciones"],
  ["Resultados","exportar","Exportar reportes"], ["Proyecto","metodologia","Metodología CRISP-DM"], ["Proyecto","acerca","Acerca del proyecto"]
];
const fmt = (v, decimals=0) => v == null ? "—" : Number(v).toLocaleString("es-BO", {minimumFractionDigits:decimals, maximumFractionDigits:decimals});
const percent = (value, n=2) => value == null ? "—" : fmt(value,n) + " %";
const rate = (value, decimals=2) => value == null ? "No disponible" : percent(value*100,decimals);
const protocolLabel = {
  Fase4_validacion_historica:"Validación histórica · Fase 4",
  Fase4_prueba_historica_solo_diagnostico:"Prueba histórica · Fase 4",
  exterior_OOF:"Evaluación exterior OOF · Fase 5",
  confirmacion_interna:"Confirmación interna · Fase 5"
};
const esc = value => String(value ?? "—").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const json = value => "<pre>"+esc(JSON.stringify(value,null,2))+"</pre>";
const title = (name,note) => "<h1>"+esc(name)+"</h1><p class='intro'>"+esc(note)+"</p>";
const panel = (heading,markup) => "<section class='panel'><h2>"+esc(heading)+"</h2>"+markup+"</section>";
const graph = (id,heading,note) => "<section class='card'><h2>"+esc(heading)+"</h2><div class='chart' id='"+id+"' aria-label='"+esc(heading)+"'></div><p class='chart-note'>"+esc(note)+"</p></section>";
const notice = text => "<p class='notice'>"+esc(text)+"</p>";
const badge = (label,v) => "<div class='card stat'><strong>"+esc(v)+"</strong><span>"+esc(label)+"</span></div>";
const table = (rows, columns) => rows.length ? "<div class='scroll' tabindex='0' role='region' aria-label='Tabla de resultados'><table><thead><tr>"+columns.map(([k,l])=>"<th scope='col'>"+esc(l||k)+"</th>").join("")+"</tr></thead><tbody>"+rows.map(r=>"<tr>"+columns.map(([k])=>"<td>"+esc(r[k])+"</td>").join("")+"</tr>").join("")+"</tbody></table></div>" : "<p>Sin registros para mostrar.</p>";
const modelNotice = "Modelo experimental. No aprobado para decisiones predictivas institucionales.";
const simNotice = "Simulación académica basada en modelos experimentales. Utilizar exclusivamente datos ficticios o ejemplos autorizados del dataset. Los resultados no constituyen diagnósticos ni evaluaciones personales válidas.";
let currentFilters = {categories:{},ranges:{}};
let currentResult = null;
let routeVersion = 0;
const offline = !base;
const snapshot = config.snapshot ? fetch(config.snapshot).then(r => {
  if (!r.ok) throw Error("No se pudo cargar la evidencia estática.");
  return r.json();
}) : null;

async function api(path,body,raw=false) {
  if (offline) {
    const catalog = await snapshot;
    if (Object.hasOwn(catalog,path)) return catalog[path];
    throw Error("Esta función requiere una API EduAnalytics conectada.");
  }
  const response = await fetch(base+"/"+path, body === undefined ? {} : raw ?
    {method:"POST",headers:{"Content-Type":"text/csv","X-Academic-Acknowledged":"true"},body} :
    {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  if (!response.ok) {
    let info; try {info=(await response.json()).detail;} catch {info="No se pudo completar la solicitud.";}
    throw Error(typeof info==="string"?info:JSON.stringify(info,null,2));
  }
  return response.headers.get("content-type")?.includes("application/json") ? response.json() : response.text();
}

function plot(id,data,layout={}) {
  const node = document.getElementById(id);
  if (!node) return;
  return Plotly.newPlot(node,data,{font:{family:"system-ui",color:"#12304b",size:12},paper_bgcolor:"#fff",plot_bgcolor:"#fff",
    width:node.clientWidth,height:290,margin:{l:56,r:18,t:18,b:65},colorway:["#087487","#18a2aa","#bd702a"],...layout},
    {responsive:true,displaylogo:false,modeBarButtonsToRemove:["lasso2d","select2d"],toImageButtonOptions:{format:"png",filename:"EduAnalytics"}});
}
let resizeTimer;
window.addEventListener("resize",()=>{
  clearTimeout(resizeTimer);
  resizeTimer=setTimeout(()=>content.querySelectorAll(".chart.js-plotly-plot").forEach(node=>{
    if(node.clientWidth>0)Plotly.relayout(node,{width:node.clientWidth});
  }),120);
});
const bars = (id, x,y, axis="Registros", palette="#087487") => plot(id,[{type:"bar",x,y,marker:{color:palette}}],{yaxis:{title:{text:axis}},xaxis:{automargin:true}});
function classGraph(id,data) {return bars(id,data.map(x=>risk[x.label]),data.map(x=>x.count),"Registros",colors);}
function grouped(id,values,axis) {return bars(id,classes.map(c=>risk[c]),classes.map(c=>values[c]),axis,colors);}
function options(items,value) {return items.map(x=>"<option value='"+esc(x.value??x)+"' "+((x.value??x)===value?"selected":"")+">"+esc(x.label??x)+"</option>").join("");}
const filterSummary = filters => [
  ...Object.entries(filters.categories).filter(([,values])=>values.length).map(([key,values])=>key+" = "+values.join(", ")),
  ...Object.entries(filters.ranges).map(([key,range])=>key+" entre "+range.join(" y "))
].join(" · ") || "Sin filtros";
function download(name, text, type) {
  const url=URL.createObjectURL(new Blob([text],{type}));
  const a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function csv(rows) {
  if (!rows.length) return "";
  const keys=Object.keys(rows[0]);
  const quote=v=>{let t=String(v??"");if(typeof v==="string"&&/^\s*[=+\-@]|^[\t\r\n]/.test(t)) t="'"+t;return '"'+t.replaceAll('"','""')+'"';};
  return [keys.map(quote).join(","),...rows.map(row=>keys.map(k=>quote(row[k])).join(","))].join("\r\n");
}
function handle(form,run) {
  form.addEventListener("submit",async event=>{
    event.preventDefault();const message=form.querySelector("[role=status]");const button=event.submitter;
    if (button) button.disabled=true;
    message.textContent="Procesando…";message.className="";
    try {await run();message.textContent="Resultado actualizado.";} catch (error) {message.textContent=error.message;message.className="error";}
    finally {if(button) button.disabled=false;}
  });
}
const staticNotice = () => notice("Demostración estática. Conecta una API EduAnalytics para utilizar esta función.");
const icon = "<svg aria-hidden='true' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='1.7'><rect x='4' y='4' width='16' height='16' rx='3'/><path d='M8 15v-3m4 3V8m4 7v-5'/></svg>";
let section="";
document.querySelector("#nav").innerHTML=panels.map(([g,id,label])=>{
  const heading=g===section?"":"<p class='nav-group'>"+esc(g)+"</p>";section=g;
  return heading+"<a class='nav-link' data-page='"+id+"' href='#"+id+"'>"+icon+esc(label)+"</a>";
}).join("");
const menu=document.querySelector("#menu");
const sidebar=document.querySelector("#sidebar");
function toggleMenu(show){sidebar.classList.toggle("open",show);menu.setAttribute("aria-expanded",String(show));if(show) sidebar.querySelector("[aria-current=page]")?.focus();}
menu.onclick=()=>toggleMenu(!sidebar.classList.contains("open"));
document.addEventListener("keydown",event=>{if(event.key==="Escape"&&sidebar.classList.contains("open")){toggleMenu(false);menu.focus();}});

const pages={};
pages.inicio=async render=>{
  const d=await api("dashboard");
  const h=d.by_risk.Weekly_GenAI_Hours;
  if(!render("<section class='hero'><div><p class='eyebrow'>Analítica académica · Grupo 5</p><h1>Uso de IA y bienestar estudiantil</h1><p>Explora cómo se distribuyen los hábitos de estudio y las etiquetas de riesgo entre estudiantes representados en el dataset.</p></div><div class='hero-kpi'><strong>"+percent(d.kpi,3)+"</strong><small>KPI observado · etiqueta High</small></div></section>"+
    "<div class='kpis'>"+badge("Registros",fmt(d.n))+badge("Variables",fmt(d.variables))+badge("Registros High",fmt(d.classes[2].count))+badge("Uso de IA promedio",fmt(d.stats.Weekly_GenAI_Hours.mean,2)+" h")+badge("Perfiles descriptivos",d.clusters)+"</div>"+
    "<div class='grid'>"+graph("class","Medium es la etiqueta más frecuente","Low, Medium y High se refieren a etiquetas originales del CSV.")+
    graph("hours","El grupo High registra más horas de IA","Media semanal: "+fmt(h.High,2)+" h en High y "+fmt(h.Low,2)+" h en Low. La asociación orienta preguntas para estudios posteriores.")+
    graph("dependency","La dependencia percibida varía por etiqueta","Promedios de la escala observada de 1 a 10.")+
    graph("study","Horas de estudio tradicional por etiqueta","Comparación descriptiva de promedios semanales.")+
    graph("major","Áreas académicas representadas","Frecuencias en el conjunto completo.")+graph("year","Años de estudio representados","Frecuencias en el conjunto completo.")+"</div>"+
    panel("Hallazgo de segmentación","<p>El perfil de mayor uso de IA reúne el 46,84 % de todos los registros High. Consulta sus denominadores y la separación limitada de los grupos.</p><a class='button secondary' href='#perfiles'>Consultar perfiles</a>")))return;
  classGraph("class",d.classes);grouped("hours",h,"h/semana");grouped("dependency",d.by_risk.Perceived_AI_Dependency,"Puntos");
  grouped("study",d.by_risk.Traditional_Study_Hours,"h/semana");
  for(const [id,key] of [["major","Major_Category"],["year","Year_of_Study"]])bars(id,Object.keys(d.groups[key]),Object.values(d.groups[key]));
};
pages.explorar=async render=>{
  const [schema,q]=await Promise.all([api("dataset/schema"),api("dataset/quality")]);
  const available=schema.filter(s=>s.name!=="Student_ID").map(s=>({value:s.name,label:s.label}));
  if(!render(title("Exploración de datos","Consulta el significado de las variables y compara distribuciones. Spearman resume asociaciones ordinales o numéricas.")+
    panel("Calidad del CSV","<p>"+fmt(q.rows)+" registros · "+q.columns+" variables · "+q.missing+" nulos · "+q.duplicates+" duplicados completos · "+fmt(q.unique_ids)+" identificadores únicos.</p>")+
    (offline?staticNotice():panel("Explora una relación","<form id='explore'><div class='form-grid'><label>Variable X<select name='x'>"+options(available,"Weekly_GenAI_Hours")+"</select></label><label>Variable Y o grupo<select name='y'><option value=''>Sin segunda variable</option>"+options(available)+"</select></label><label>Vista<select name='chart'>"+options([["histogram","Histograma"],["bar","Barras"],["box","Boxplot"],["scatter","Dispersión"],["heatmap","Correlaciones de Spearman"],["group","Barras agrupadas"],["stack","Barras apiladas"],["table","Tabla"]].map(([value,label])=>({value,label})))+"</select></label></div><p><label><input type='checkbox' name='useFilters'> Usar los filtros de Análisis segmentado</label></p><button>Explorar</button><p role='status'></p></form><div id='exploreOut'></div>"))+
    panel("Diccionario de 16 variables",table(schema.map(x=>({...x,domain:"categories" in x?x.categories.join(", "):fmt(x.min,2)+" a "+fmt(x.max,2)})),[["name","Variable"],["label","Descripción corta"],["kind","Tipo"],["unit","Unidad"],["domain","Dominio observado"],["description","Definición"]]))))return;
  if(offline)return;
  const form=document.querySelector("#explore");
  handle(form,async()=>{
    const {x,y,chart}=Object.fromEntries(new FormData(form));
    const sx=schema.find(s=>s.name===x), sy=schema.find(s=>s.name===y);
    const numeric=v=>v&&["integer","number"].includes(v.kind);
    if((["histogram","box","scatter"].includes(chart)&&!numeric(sx))||(chart==="scatter"&&!numeric(sy))||(["group","stack"].includes(chart)&&(!sy||numeric(sx)||numeric(sy)||x===y))||(chart==="bar"&&numeric(sx)))throw Error("Elige variables compatibles con la vista. Barras para categorías y dispersión para dos numéricas.");
    const d=await api("analytics/explore",{x,y:y||null,chart,filters:form.elements.useFilters.checked?currentFilters:undefined});
    const labels=v=>v.label+(v.unit?" ("+v.unit+")":"");
    const out=document.querySelector("#exploreOut");
    if(!d.n){out.innerHTML=notice("Ningún registro coincide con los filtros aplicados.");return;}
    out.innerHTML=(chart==="table"?"":"<div class='chart' id='exploreChart'></div>")+"<p>Estadísticas sobre "+fmt(d.n)+" filas. Histogramas, cajas y dispersión usan una muestra fija de "+fmt(d.sample.length)+". IQR describe valores extremos.</p>"+table(Object.entries(d.statistics).flatMap(([variable,m])=>Object.entries(m).map(([stat,value])=>({variable,stat,value:fmt(value,3)}))),[["variable","Variable"],["stat","Medida"],["value","Valor"]]);
    if(chart==="heatmap"){
      const c=d.correlations, names=c.names.map(name=>schema.find(row=>row.name===name).label);
      out.insertAdjacentHTML("afterbegin","<h3>Correlaciones de Spearman</h3><p>"+fmt(c.n)+" registros · "+esc(c.unit)+" Coeficiente de −1 a +1. "+esc(filterSummary(c.filters))+".</p><p>"+esc(c.limitation)+" El EDA también reporta Pearson para asociaciones lineales de GPA.</p>");
      out.insertAdjacentHTML("beforeend","<button type='button' class='secondary' id='downloadCorrelation'>Descargar correlaciones CSV</button>");
      plot("exploreChart",[{type:"heatmap",x:names,y:names,z:c.values,zmin:c.scale[0],zmax:c.scale[1],colorscale:"RdBu",
        colorbar:{title:{text:"ρ"}},hovertemplate:"%{y} · %{x}<br>Spearman ρ=%{z:.3f}<extra></extra>"}],{height:460,margin:{l:64,b:80,t:8,r:10},xaxis:{automargin:true,tickangle:-42},yaxis:{automargin:true}});
      out.querySelector("#downloadCorrelation").onclick=()=>download("correlaciones-spearman.csv",csv(c.names.flatMap((x,i)=>c.names.map((y,j)=>({
        variable_x:x,variable_y:y,method:c.method,coefficient:c.values[i][j],scale_min:c.scale[0],scale_max:c.scale[1],
        records:c.n,unit:c.unit,filters:JSON.stringify(c.filters),source:c.source,limitation:c.limitation
      })))),"text/csv;charset=utf-8");
    }
    else if(chart==="histogram")plot("exploreChart",[{type:"histogram",x:d.sample.map(r=>r[x])}],{xaxis:{title:{text:labels(sx)}}});
    else if(chart==="box")plot("exploreChart",[{type:"box",y:d.sample.map(r=>r[x]),x:y?d.sample.map(r=>r[y]):undefined}],{yaxis:{title:{text:labels(sx)}}});
    else if(chart==="scatter")plot("exploreChart",[{type:"scattergl",mode:"markers",x:d.sample.map(r=>r[x]),y:d.sample.map(r=>r[y]),marker:{size:5,opacity:.4}}],{xaxis:{title:{text:labels(sx)}},yaxis:{title:{text:labels(sy)}}});
    else if(chart==="bar")bars("exploreChart",Object.keys(d.statistics[x]),Object.values(d.statistics[x]));
    else if(["group","stack"].includes(chart)){
      const groups=[...new Set(d.contingency.map(r=>r[y]))];plot("exploreChart",groups.map(k=>({type:"bar",name:String(k),x:d.contingency.filter(r=>r[y]===k).map(r=>r[x]),y:d.contingency.filter(r=>r[y]===k).map(r=>r.n)})),{barmode:chart==="stack"?"stack":"group"});
    }
  });
};
pages.segmentos=async render=>{
  const fields=await api("dataset/options");
  if(!render(title("Análisis segmentado","Combina categorías e intervalos. El KPI global conserva su denominador de 50.000 registros.")+(offline?staticNotice():panel("Filtros combinados",
    "<form id='filters'><div class='form-grid'>"+fields.map(f=>f.categories?"<label>"+esc(f.label)+"<select data-category='"+f.name+"'><option value=''>Todas</option>"+options(f.categories,currentFilters.categories[f.name]?.[0])+"</select></label>":"<label>"+esc(f.label)+" · mínimo<input type='number' step='any' data-min='"+f.name+"' placeholder='"+f.min+"' value='"+(currentFilters.ranges[f.name]?.[0]??"")+"'></label><label>"+esc(f.label)+" · máximo<input type='number' step='any' data-max='"+f.name+"' placeholder='"+f.max+"' value='"+(currentFilters.ranges[f.name]?.[1]??"")+"'></label>").join("")+"</div><button>Aplicar filtros</button> <button class='secondary' type='button' id='clear'>Restablecer</button><p role='status'></p></form>")+"<div id='filtered'></div>")))return;
  if(offline)return;
  const form=document.querySelector("#filters");
  async function apply(){
    const f={categories:{},ranges:{}};
    form.querySelectorAll("[data-category]").forEach(el=>{if(el.value)f.categories[el.dataset.category]=[el.value];});
    fields.filter(x=>"min" in x).forEach(x=>{const lo=form.querySelector("[data-min="+x.name+"]").value;const hi=form.querySelector("[data-max="+x.name+"]").value;if(lo||hi)f.ranges[x.name]=[lo?Number(lo):x.min,hi?Number(hi):x.max];});
    const d=await api("analytics/filter",f);currentFilters=f;
    document.querySelector("#filtered").innerHTML="<div class='grid three'>"+badge("Registros seleccionados",fmt(d.n))+badge("High del subconjunto",percent(d.kpi,3))+badge("High global",percent(d.global_kpi,3))+"</div>"+(d.comparison_note?notice(d.comparison_note):"")+
      (d.n?(d.small?notice("Subconjunto pequeño. Interpreta sus proporciones con cautela."):"")+graph("filteredChart","Distribución del subconjunto","Cada barra cuenta etiquetas observadas tras aplicar filtros.")+panel("Promedios y medianas",table(Object.entries(d.stats).map(([v,m])=>({v,mean:fmt(m.mean,2),median:fmt(m.median,2)})),[["v","Variable"],["mean","Promedio"],["median","Mediana"]]))+
      "<p><a href='#recomendaciones'>Ver recomendaciones con estos filtros</a></p>":notice("Ningún registro coincide. Amplía los intervalos o cambia las categorías."));
    if(d.n)classGraph("filteredChart",d.classes);
  }
  handle(form,apply);
  document.querySelector("#clear").onclick=()=>{form.querySelectorAll("input,select").forEach(el=>el.value="");form.requestSubmit();};
  await apply();
};
function metricRows(m) {
  return [["Accuracy",m.accuracy],["Balanced Accuracy",m.balanced_accuracy],["F1 macro",m.macro_f1],["Precision High",m.high.precision],["Recall High",m.high.recall],["F2 High",m.high.f2]].map(([name,value])=>({name,value:fmt(value,6)})).concat([{name:"Falsos negativos High",value:m.high.fn},{name:"Falsos positivos High",value:m.high.fp}]);
}
function confusion(id,m) {plot(id,[{type:"heatmap",x:classes,y:classes,z:m.confusion,text:m.confusion,texttemplate:"%{text}",colorscale:"Blues",showscale:false}],{xaxis:{title:{text:"Etiqueta estimada"}},yaxis:{title:{text:"Etiqueta observada"},autorange:"reversed"}});}
function treeView(data,tag,selected=[]) {
  const container=document.getElementById(tag);
  if(!container||!data.nodes?.length)return;
  const lookup=new Map(data.nodes.map(n=>[n.id,n]));const depths=[[0]];
  for(let i=0;i<data.depth;i++)depths.push(depths[i].flatMap(id=>[lookup.get(id).left,lookup.get(id).right].filter(x=>x>=0)));
  const levels=depths.map((row,i)=>"<details "+(i<3||row.some(id=>selected.includes(id))?"open":"")+"><summary>"+(i===0?"Raíz":"Nivel "+i)+"</summary><div class='tree-row'>"+row.map(id=>"<button type='button' data-node='"+id+"' class='"+(selected.includes(id)?"":"secondary")+"'>Nodo "+id+"</button>").join("")+"</div></details>").join("");
  container.innerHTML=levels+"<div data-nodeinfo aria-live='polite'></div>";
  const show=id=>{
    const n=lookup.get(id);
    container.querySelector("[data-nodeinfo]").innerHTML="<p><strong>Nodo "+n.id+"</strong> · "+(n.feature?esc(n.feature)+" ≤ "+fmt(n.threshold,5)+" · izquierda "+n.left+" · derecha "+n.right:"Hoja")+" · "+fmt(n.n)+" registros</p>"+table(Object.entries(n.distribution).map(([label,v])=>({label,percent:percent(v*100)})),[["label","Clase"],["percent","Proporción del nodo"]]);
  };
  container.onclick=e=>{if(e.target.dataset.node)show(Number(e.target.dataset.node));};
  show(selected.at(-1)??0);
}
async function modelPage(key,render){
  const data=await api("models/"+key), m=data.metrics, isTree=key==="tree";
  if(!render(title(isTree?"Árbol de decisión":"Regresión logística",isTree?"Cada división del árbol compara una entrada transformada con un umbral. Las hojas conservan la distribución de etiquetas del ajuste.":"El modelo combina entradas escaladas y categorías codificadas para estimar etiquetas. Los coeficientes describen el modelo regularizado.")+
    notice(modelNotice)+"<p>"+esc(data.protocol)+" · "+esc(data.experiment)+"</p>"+(data.available?"":notice("Artefacto incompatible o ausente. Inferencia deshabilitada."))+
    "<div class='grid'>"+panel("Desempeño observado",table(metricRows(m),[["name","Métrica"],["value","Resultado"]]))+graph("matrix","Matriz de confusión","Filas: etiqueta real. Columnas: decisión del modelo.")+"</div>"+
    panel("Configuración y variables","<details><summary>Hiperparámetros</summary>"+json(data.settings.params)+"</details><p>Se usan los 14 predictores de preparación, incluido el GPA final y la retención.</p>"+
      (isTree?"<p>El árbol usa argmax. Sus numéricas mantienen la unidad original. Para one-hot, ≤0,5 significa ausencia de la categoría.</p>":"<p>High cuando su estimación alcanza 0,55. En otro caso se elige entre Low y Medium. One-hot conserva todas las categorías y las estimaciones ponderadas presentan límites de calibración.</p>"))+
    (isTree&&data.nodes?panel("Árbol interactivo · "+data.nodes.length+" nodos","<p>Expande niveles y selecciona un nodo para ver su condición y distribución.</p><div id='treeView'></div><details><summary>Reglas completas</summary><pre>"+esc(data.rules)+"</pre></details>"):isTree?"":graph("coef","Coeficientes por clase","Se muestran los mayores coeficientes absolutos de cada clase. No expresan efectos causales."))+
    panel("Importancia de variables",table(data.importance.map(r=>({...r,mean:fmt(r.mean,5)})),[["feature","Característica"],["method","Método"],["mean","Importancia media"]]))+
    (!isTree?graph("cal","Fiabilidad de la estimación High","Confirmación interna de la logística ponderada. La diagonal indica acuerdo perfecto entre estimación media y frecuencia observada."):"")))return;
  confusion("matrix",m);if(isTree)treeView(data,"treeView");
  else{
    plot("coef",classes.map(c=>{const a=data.coefficients.filter(x=>x.class===c).sort((u,v)=>Math.abs(v.coefficient)-Math.abs(u.coefficient)).slice(0,6);return {type:"bar",name:c,orientation:"h",x:a.map(x=>x.coefficient),y:a.map(x=>x.feature.split("__").at(-1))};}),{height:540,margin:{l:135,r:12,t:10,b:35},yaxis:{automargin:true}});
    const bins=data.calibration.filter(r=>r.class==="High"&&r.dataset==="confirmacion_interna_principal_logistica");
    plot("cal",[{x:[0,1],y:[0,1],mode:"lines",name:"Diagonal"},{x:bins.map(r=>r.mean_probability),y:bins.map(r=>r.observed_frequency),mode:"markers+lines",name:"Logística"}],{xaxis:{range:[0,1],title:{text:"Estimación media"}},yaxis:{range:[0,1],title:{text:"Frecuencia High"}}});
  }
}
pages.arbol=render=>modelPage("tree",render);
pages.logistica=render=>modelPage("logistic",render);
pages.simulador=async render=>{
  if(offline){render(title("Simulador académico","Ejemplos históricos, formulario ficticio y lotes CSV.")+staticNotice());return;}
  const [schema,examples,tree]=await Promise.all([api("dataset/schema"),api("simulation/examples"),api("models/tree")]);
  const fields=schema.filter(s=>s.predictor);
  if(!render(title("Simulador académico","Consulta dos decisiones experimentales sobre un mismo perfil.")+notice(simNotice)+
    "<div class='toolbar'><button type='button' data-mode='example'>Ejemplos</button><button type='button' data-mode='manual' class='secondary'>Formulario</button><button type='button' data-mode='batch' class='secondary'>CSV</button></div>"+
    "<section class='panel'><div id='inputs'></div><div id='simResult'></div></section>"))return;
  const holder=document.querySelector("#inputs"),out=document.querySelector("#simResult");
  function mode(kind){
    document.querySelectorAll("[data-mode]").forEach(b=>{b.classList.toggle("secondary",b.dataset.mode!==kind);b.setAttribute("aria-pressed",String(b.dataset.mode===kind));});
    let inputs="";
    if(kind==="example")inputs="<label>Registro de ejemplo<select name='example'>"+options(examples.map(x=>({value:x.code,label:"Ejemplo "+x.code+" · "+risk[x.label]})))+"</select></label>";
    if(kind==="manual")inputs="<div class='form-grid'>"+fields.map(x=>"<label>"+esc(x.label)+(x.unit?" · "+esc(x.unit):"")+(x.categories?"<select required name='"+x.name+"'>"+options(x.categories.map(v=>({value:String(v),label:typeof v==="boolean"?(v?"Sí":"No"):v})))+"</select>":"<input required type='number' name='"+x.name+"' step='"+(x.kind==="integer"?"1":"any")+"' value='"+(x.kind==="integer"?Math.round((x.min+x.max)/2):(x.min+x.max)/2)+"'>")+"<small>"+esc(x.categories?x.description:"Observado: "+x.min+" a "+x.max)+"</small></label>").join("")+"</div>";
    if(kind==="batch")inputs="<div class='toolbar'><a href='"+esc(base)+"/simulation/template' class='button secondary'>Plantilla CSV</a><a href='"+esc(base)+"/simulation/template?example=true' class='button secondary'>Ejemplo ficticio</a></div><label>CSV de características ficticias<input type='file' accept='.csv,text/csv' name='file' required></label>";
    holder.innerHTML="<form id='simform'>"+inputs+"<p><label><input type='checkbox' required name='ack'> Confirmo el uso académico de este ejemplo.</label></p><button>Ejecutar simulación</button><p role='status'></p></form>";out.innerHTML="";
    handle(holder.querySelector("form"),async()=>{
      const values=new FormData(holder.querySelector("form"));
      if(kind==="batch"){
        const file=values.get("file");
        if(!/\.csv$/i.test(file.name))throw Error("Selecciona un archivo .csv.");
        const d=await api("simulation/batch",file,true);
        const rows=d.results.map(r=>({fila:r.row,arbol:r.tree.label,logistica:r.logistic.label,coinciden:r.agreement,
          ...Object.fromEntries(["tree","logistic"].flatMap(k=>classes.map(c=>[k+"_"+c,r[k].estimates?.[c]]))),avisos:r.warnings.join(" · ")}));
        out.innerHTML=panel("Resultados de "+fmt(d.n)+" filas",table(rows.slice(0,20),[["fila","Fila"],["arbol","Árbol"],["logistica","Logística"],["coinciden","Coinciden"],["avisos","Avisos"]])+"<div class='toolbar'><button id='csvResult'>Descargar resultados CSV</button><button id='jsonResult' class='secondary'>Descargar JSON</button></div>");
        out.querySelector("#csvResult").onclick=()=>download("simulacion.csv",csv(rows),"text/csv");
        out.querySelector("#jsonResult").onclick=()=>download("simulacion.json",JSON.stringify(d,null,2),"application/json");
        return;
      }
      const features=Object.fromEntries(fields.map(k=>[k.name,k.kind==="boolean"?values.get(k.name)==="true":k.kind==="category"?values.get(k.name):Number(values.get(k.name))]));
      const d=await api("simulation",kind==="example"?{example:Number(values.get("example")),acknowledged:true}:{features,acknowledged:true});currentResult=d;
      out.innerHTML=(d.original_label?"<p>Etiqueta original del ejemplo: <strong>"+esc(risk[d.original_label])+"</strong></p>":"")+
        (d.warnings.length?notice(d.warnings.join(" " )):"")+"<div class='grid'>"+["tree","logistic"].map((key,i)=>panel(i?"Regresión logística":"Árbol de decisión",d[key].available?"<p><strong>"+esc(risk[d[key].label])+"</strong> · "+(i?"Umbral High 0,55":"argmax")+"</p><p>Estimaciones del modelo respecto de las etiquetas del dataset.</p>"+table(classes.map(c=>({c:risk[c],v:percent(d[key].estimates[c]*100)})),[["c","Etiqueta"],["v","Estimación"]]):notice("Artefacto no disponible."))).join("")+"</div>"+
        "<p>"+(d.agreement==null?"Comparación no disponible.":d.agreement?"Los modelos coinciden.":"Los modelos discrepan.")+"</p><details><summary>Características utilizadas</summary>"+table(fields.map(f=>({name:f.label,value:d.features[f.name]})),[["name","Campo"],["value","Valor"]])+"</details>"+
        (d.tree.path?panel("Ruta exacta del árbol","<p>Nodos: "+d.tree.path.join(" → ")+"</p><div id='simulationTree'></div>"):"");
      if(d.tree.path)treeView(tree,"simulationTree",d.tree.path);
    });
  }
  document.querySelectorAll("[data-mode]").forEach(button=>button.onclick=()=>mode(button.dataset.mode));
  mode("example");
};
pages.perfiles=async render=>{
  const d=await api("clusters"), peak=d.profiles.find(p=>p.Cluster===1);
  if(!render(title("Perfiles de estudiantes","Tres agrupaciones descriptivas construidas con seis variables de hábitos y desempeño.")+
    notice("Aprobado con restricciones descriptivas. Silhouette "+fmt(d.evaluation.metrics.silhouette_sample,6)+" indica separación limitada. ARI de 0,977 a 0,981 describe estabilidad entre inicializaciones.")+
    "<div class='grid three'>"+d.profiles.map(p=>"<section class='card'><h2>"+esc(p.name)+"</h2><p>"+fmt(p.n)+" registros · "+percent(p.percent_total)+" del total</p><p>"+percent(p.percent_high_within)+" High dentro del perfil</p><p>"+percent(p.percent_all_high)+" de todos los High</p></section>").join("")+"</div>"+
    panel("Mayor concentración de registros High","<p>El perfil de mayor uso de IA contiene "+fmt(peak.high_n)+" registros High. La proporción interna equivale a "+fmt(peak.ratio_global,2)+" veces la línea base del CSV.</p>")+
    "<div class='grid'>"+graph("clusterRisk","Distribución observada por perfil","El cruce con la etiqueta se hizo después de agrupar.")+
    graph("center","Centroides en escalas comparables","El color indica posición relativa por variable entre los tres centroides. La celda muestra el valor en la unidad original.")+"</div>"+
    panel("Centroides en unidades originales",table(d.centroids.map(r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,k==="Cluster"?v:fmt(v,2)]))),Object.keys(d.centroids[0]).map(k=>[k,k])))))return;
  plot("clusterRisk",classes.map((c,i)=>({type:"bar",name:risk[c],x:d.profiles.map(p=>"Perfil "+(p.Cluster+1)),y:d.profiles.map(p=>p[c]),marker:{color:colors[i]}})),{barmode:"stack"});
  const keys=Object.keys(d.centroids[0]).filter(k=>k!=="Cluster");
  plot("center",[{type:"heatmap",x:keys.map(k=>k.replaceAll("_"," ")),y:d.centroids.map(r=>"Perfil "+(r.Cluster+1)),z:d.centroids.map(r=>keys.map(k=>{const a=d.centroids.map(p=>p[k]);return (r[k]-Math.min(...a))/(Math.max(...a)-Math.min(...a)||1);})),text:d.centroids.map(r=>keys.map(k=>fmt(r[k],2))),texttemplate:"%{text}",colorscale:"Blues",showscale:false}],{xaxis:{automargin:true,tickangle:35}});
};
pages.evaluacion=async render=>{
  const [now,hist]=await Promise.all([api("evaluation"),api("evaluation/history")]);
  if(!render(title("Evaluación y evolución de modelos","El desempeño de cada experimento depende de las muestras y del criterio de aceptación utilizados.")+
    notice("Primera iteración: pérdida cero de F1 macro. Segunda: tolerancia 0,005, Precision High ≥60 % y mejora de Recall High. Dictamen de ambas: clasificadores experimentales.")+
    "<div class='grid'>"+now.models.map((a,i)=>panel(i?"Logística · confirmación":"Árbol · confirmación",table(metricRows(a.metrics),[["name","Métrica"],["value","Resultado"]])+"<div id='eval"+i+"' class='chart'></div><details><summary>Métricas por clase</summary>"+table(Object.entries(a.metrics.by_class).map(([c,v])=>({c,p:fmt(v.precision,4),r:fmt(v.recall,4),f:fmt(v.f1,4),s:v.support})),[["c","Clase"],["p","Precision"],["r","Recall"],["f","F1"],["s","Soporte"]])+"</details>")).join("")+"</div>"+
     panel("Historial por protocolo","<p>Cuando un modelo marca más perfiles High, puede detectar más etiquetas reales y sumar falsas alarmas. F2 da más peso al Recall de High. Los valores recalculados de las fases anteriores son descriptivos.</p><label>Protocolo<select id='protocol'>"+options([...new Set(hist.map(x=>x.protocol))].map(value=>({value,label:protocolLabel[value]||value})))+"</select></label><p><small>Desplaza la tabla horizontalmente para ver todas las medidas.</small></p><div id='history'></div>")))return;
  now.models.forEach((r,i)=>confusion("eval"+i,r.metrics));
  const selector=document.querySelector("#protocol");
  function show(){
    const rows=hist.filter(x=>x.protocol===selector.value).map(x=>({...x,n:fmt(x.n),accuracy:rate(x.accuracy),balanced_accuracy:rate(x.balanced_accuracy),
      macro_f1:x.macro_f1==null?"No disponible":fmt(x.macro_f1,6),f2_high:x.f2_high==null?"No disponible":fmt(x.f2_high,6),
      recall_high:rate(x.recall_high),precision_high:rate(x.precision_high)}));
    document.querySelector("#history").innerHTML=table(rows,[["stage","Etapa"],["family","Modelo"],["scenario","Escenario"],["n","Registros"],
      ["accuracy","Accuracy"],["balanced_accuracy","Balanced Accuracy"],["macro_f1","F1 macro"],["precision_high","Precision High"],
      ["recall_high","Recall High"],["f2_high","F2 High"],["fn_high","FN"],["fp_high","FP"]])+
      "<details><summary>Origen y tipo de evidencia</summary>"+table(rows,[["experiment","Experimento"],["family","Modelo"],["scenario","Escenario"],
        ["evidence_type","Evidencia"],["f2_origin","Procedencia de F2"],["source","Predicciones conservadas"]])+"</details>";
  }
  selector.onchange=show;show();
};
pages.recomendaciones=async render=>{
  const [rules,profiles]=await Promise.all([api("recommendations",currentFilters),api("clusters")]);
  const cards=rules=>rules.map(r=>panel(r.name,"<p>"+esc(r.recommendation)+"</p><details><summary>Condición, evidencia y fuente</summary><p>"+esc(r.condition)+"</p>"+json(r.evidence)+"<p>"+esc(r.source)+" · "+esc(r.limit)+"</p></details>")).join("");
  if(!render(title("Recomendaciones académicas","Propuestas agregadas con condiciones transparentes para orientar exploración y formación.")+
    (offline?notice("La demostración incluye las recomendaciones generales del conjunto completo."):"<p><a href='#segmentos'>Consultar o cambiar filtros</a></p>")+
    (offline?"":"<form id='ruleContext' class='toolbar'><label>Contexto de las recomendaciones<select name='profile'><option value=''>Filtros activos</option>"+options(profiles.profiles.map(p=>({value:p.Cluster,label:p.name})))+"</select></label><button>Consultar</button><p role='status'></p></form>")+
    "<div id='ruleCards'>"+cards(rules)+"</div>"))return;
  const form=document.querySelector("#ruleContext");
  if(form)handle(form,async()=>{
    const profile=form.elements.profile.value;
    const result=await api("recommendations",profile===""?currentFilters:{profile:Number(profile)});
    document.querySelector("#ruleCards").innerHTML=cards(result);
  });
};
pages.exportar=async render=>{
  if(!render(title("Exportar reportes","Descarga resultados agregados y evidencia. Los CSV de indicadores y filtros incluyen medias, medianas y metadatos. Las gráficas contienen su propio botón de descarga PNG.")+
    (offline?staticNotice():panel("Generar archivo","<form id='report'><div class='form-grid'><label>Contenido<select name='kind'>"+options(["dashboard","filtered","clusters","evaluation"])+"</select></label><label>Formato<select name='format'>"+options(["csv","json","html"])+"</select></label></div><button>Generar reporte</button><p role='status'></p></form><p>Los reportes HTML se pueden abrir e imprimir como PDF en el navegador.</p><div id='preview'></div>"))+
    (currentResult?"<p><button id='singleExport' class='secondary'>Descargar última simulación JSON</button></p>":"")))return;
  if(offline)return;
  handle(document.querySelector("#report"),async()=>{
    const input=Object.fromEntries(new FormData(document.querySelector("#report")));
    const data=await api("reports/export",{...input,filters:currentFilters});
    const name="eduanalytics-"+input.kind+"."+input.format;
    download(name,typeof data==="string"?data:JSON.stringify(data,null,2),{csv:"text/csv",json:"application/json",html:"text/html"}[input.format]);
    if(input.format==="html"){
      const box=document.querySelector("#preview");box.replaceChildren();
      const link=document.createElement("a");link.textContent="Abrir reporte imprimible";link.className="button secondary";link.target="_blank";link.rel="noopener";link.href=URL.createObjectURL(new Blob([data],{type:"text/html"}));box.append(link);
    }
  });
  document.querySelector("#singleExport")?.addEventListener("click",()=>download("simulacion.json",JSON.stringify(currentResult,null,2),"application/json"));
};
pages.metodologia=async render=>{
  const [phases,d,history]=await Promise.all([api("methodology"),api("dashboard"),api("evaluation/history")]);
  const metrics=history.filter(r=>r.scenario==="principal"&&r.protocol==="confirmacion_interna"&&r.family!=="referencia");
  const historical=history.filter(r=>r.scenario==="principal"&&r.protocol==="Fase4_validacion_historica");
  const stageName=r=>r.stage.replace("Fase 5 · ","")+" · "+(r.family==="arbol"?"Árbol":"Logística");
  const feedback="<div class='crisp-loops' aria-label='Dos retornos entre evaluación y modelado'>"+
    [1,2].map(i=>"<div class='crisp-loop'><strong>Iteración "+i+"</strong><span>Evaluar</span><b aria-label='regresa a'>↶</b><span>Modelar</span><b aria-label='vuelve a'>→</b><span>Evaluar</span></div>").join("")+"</div>";
  const evidence=[
    "<div class='grid three'>"+badge("Registros del CSV",fmt(d.n))+badge("Etiquetas High",fmt(d.classes[2].count))+badge("KPI observado",percent(d.kpi,3))+"</div>",
    "<div class='grid'>"+graph("methodRisk","Etiquetas observadas","Conteos del CSV completo.")+graph("methodHours","Horas semanales de IA","Medias por etiqueta dentro del CSV.")+"</div>",
    "<figure class='split-figure'><figcaption>Particiones estratificadas · 50.000 registros</figcaption><div class='split-track' aria-hidden='true'><span></span><span></span><span></span></div><div class='bubbles'><span>35.000 · Entrenamiento</span><span>7.500 · Validación</span><span>7.500 · Prueba interna</span></div></figure>",
    graph("methodModels","La comparación que abrió la evaluación","Macro F1 en validación fija. La prueba interna de la logística se analiza por separado."),
    feedback+graph("methodTradeoff","Precision y Recall de High","Comparación descriptiva sobre 7.500 registros de confirmación interna.")+
      table(metrics.map(r=>({model:stageName(r),f1:fmt(r.macro_f1,6),f2:fmt(r.f2_high,6),precision:rate(r.precision_high),recall:rate(r.recall_high)})),
        [["model","Modelo"],["f1","F1 macro"],["f2","F2 High"],["precision","Precision High"],["recall","Recall High"]]),
    "<div class='crisp-flow' aria-label='Arquitectura de la aplicación'><span>Navegador</span><b aria-hidden='true'>→</b><span>API FastAPI</span><b aria-hidden='true'>→</b><span>CSV y artefactos verificados</span></div><p><a href='#inicio'>Explorar la aplicación</a></p>"
  ];
  if(!render(title("Metodología del proyecto","Cómo una pregunta educativa se convirtió en evidencia retrospectiva y en una aplicación local.")+
    "<div class='timeline crisp'>"+phases.map((p,i)=>panel("Fase "+(i+1)+" · "+p.name,
      "<h3>"+esc(p.question)+"</h3><p>"+esc(p.objective)+"</p><dl class='crisp-details'><div><dt>Qué hicimos</dt><dd>"+esc(p.work)+
      "</dd></div><div><dt>Cómo lo hicimos</dt><dd>"+esc(p.method)+"</dd></div></dl>"+evidence[i]+
      "<p><strong>Resultado</strong> "+esc(p.result)+"</p><p><strong>Decisión</strong> "+esc(p.decision)+"</p>"+
      "<p class='crisp-next'><strong>Continuidad</strong> "+esc(p.handoff)+"</p><div class='crisp-sources'>"+
      p.sources.map(item=>"<a href='"+esc(item.url)+"' download>"+esc(item.label.replaceAll("_"," "))+"</a>").join("")+"</div>")).join("")+"</div>"))return;
  classGraph("methodRisk",d.classes);
  grouped("methodHours",d.by_risk.Weekly_GenAI_Hours,"h/semana");
  bars("methodModels",historical.map(r=>r.family),historical.map(r=>r.macro_f1),"F1 macro");
  plot("methodTradeoff",["precision_high","recall_high"].map((key,i)=>({type:"bar",name:i?"Recall High":"Precision High",
    x:metrics.map(stageName),y:metrics.map(r=>r[key]),hovertemplate:"%{x}<br>%{y:.2%}<extra></extra>"})),
    {barmode:"group",margin:{l:55,r:12,t:10,b:92},xaxis:{automargin:true,tickangle:-24},yaxis:{tickformat:".0%",range:[0,.8]},legend:{orientation:"h",y:1.15}});
};
pages.acerca=async render=>{
  const p=await api("project");
  render(title("Acerca de EduAnalytics",p.title)+panel("Proyecto académico","<img width='250' src='./ui/assets/brand.webp' alt='Logotipo oficial EduAnalytics'><p>"+esc(p.university)+" · "+esc(p.course)+" · "+esc(p.group)+"</p><h3>Integrantes</h3><ul>"+p.team.map(x=>"<li>"+esc(x)+"</li>").join("")+"</ul>"+
    "<p>"+esc(p.objective)+"</p><p><a href='"+esc(p.dataset)+"'>Dataset de Kaggle</a> · "+esc(p.license)+" · <a href='"+esc(p.repository)+"'>Repositorio oficial</a></p>")+
    panel("Transparencia metodológica","<p>"+esc(p.limitation)+" La unidad de análisis es el estudiante representado por un registro. UNIFRANZ corresponde al equipo.</p><p>Uso académico retrospectivo. Las asociaciones no establecen causalidad y las etiquetas carecen de interpretación diagnóstica. Los resultados no se utilizan para sanciones ni intervenciones individuales.</p><p>FastAPI, HTML, CSS, JavaScript, Plotly y scikit-learn.</p>"));
};
async function navigate(){
  if(location.hash==="#content")return;
  const requested=location.hash.slice(1),page=Object.hasOwn(pages,requested)?requested:"inicio",version=++routeVersion;
  document.querySelectorAll("[data-page]").forEach(a=>a.dataset.page===page?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));
  document.querySelector("#breadcrumb").textContent=panels.find(p=>p[1]===page)[2];
  document.querySelector("#mode").textContent=offline?"Demostración estática":"Entorno académico";
  toggleMenu(false);
  for(const chart of content.querySelectorAll(".js-plotly-plot"))Plotly.purge(chart);
  content.innerHTML="<p role='status'>Cargando…</p>";content.setAttribute("aria-busy","true");
  const render=markup=>{if(version!==routeVersion)return false;content.innerHTML=markup;return true;};
  try{await pages[page](render);}catch(error){render("<p class='error' role='alert'>"+esc(error.message)+"</p>");}
  finally{if(version===routeVersion){content.setAttribute("aria-busy","false");if(requested){content.focus({preventScroll:true});window.scrollTo(0,0);}}}
}
window.addEventListener("hashchange",navigate);
navigate();
