import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import { GlobalFonts } from '@napi-rs/canvas';

const [dataPath, workspaceDir, SKILL_DIR, RUNTIME_PYTHON, fontDir] = process.argv.slice(2);
if (!fontDir) throw new Error('Usage: build_export_appendix.mjs data.json workspace skill_dir runtime_python font_dir');



const fonts=fontDir;
for(const name of ['DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Oblique.ttf','DejaVuSans-BoldOblique.ttf']){
  GlobalFonts.registerFromPath(path.join(fonts,name),'DejaVu Sans');
}
const {applyPresentationChartFont,finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,'container_tools/artifact_tool_utils.mjs')).href);
const packet=JSON.parse(await fs.readFile(dataPath,'utf8'));
const data=packet.main;
await fs.mkdir(path.join(workspaceDir,'build'),{recursive:true});
await fs.mkdir(path.join(workspaceDir,'output'),{recursive:true});
const W=1279.968,H=720,ink='#143340',primary='#2D728F',muted='#5B6B75',band='#E2EEF2';
const presentation=Presentation.create({slideSize:{width:W,height:H}});
function box(slide,name,x,y,w,h,fill='none',stroke='none',dash='solid'){
  return slide.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,
    line:{style:dash,fill:stroke,width:stroke==='none'?0:1}});
}
function text(slide,name,value,x,y,w,h,size,color=ink,bold=false,italic=false,align='left'){
  const sh=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  sh.text=[{runs:[{run:value,style:{typeface:'DejaVu Sans',fontSize:`${size}pt`,bold,italic,color}}]}];
  sh.text.style={fontSize:size*96/72,fontFamily:'DejaVu Sans',color,bold,italic,alignment:align,verticalAlignment:'top',insets:0,wrap:true};
  return sh;
}
for(const [index,page] of data.pages.entries()){
  const slide=presentation.slides.add();slide.background.fill='#FFFFFF';
  box(slide,'left-edge',0,0,15.36,H,primary);
  const sectionLabels=['Overview','Global','Domestic','VAR forecast','Risks','Conclusion'];
  const gap=13.44,seg=(1164.48-gap*5)/6;
  sectionLabels.forEach((label,i)=>{
    const x=57.6+i*(seg+gap);
    text(slide,`section-${i+1}`,`${i+1}  ${label}`,x,25.92,seg,18,8.5,i===4?ink:muted,i===4);
    box(slide,`progress-track-${i}`,x,55.2,seg,4.32,band);
    if(i<4)box(slide,`progress-fill-${i}`,x,55.2,seg,4.32,primary);
    if(i===4){box(slide,'risk-progress',x,55.2,seg*.8,4.32,primary);box(slide,'risk-marker',x+seg*.8-1.92,51.6,3.84,11.52,'#F49E4C');}
  });
  const isCpi=page.outcome==='cpi';
  text(slide,'slide-title',isCpi?'US Export Shock Scenarios':'US Export Shock Scenarios: GDP Growth',57.6,130,1164.48,48,28,ink,true);
  text(slide,'scenario-timing','Canadian exports to the US fall 5% or 10% for eight quarters from 2026Q4, then recover in 2028Q4',57.6,180.48,1164.48,30,13,muted,false,true);
  // Native chart with transparent plot area over an editable forecast-period band.
  const cx=57.6,cy=218.88,cw=739.2,ch=408;
  box(slide,'forecast-shading',cx+cw*.58,cy+9,cw*.395,283,band);
  const chartSeries=page.series.map(s=>({name:s.name,xValues:page.x,
    values:s.name==='Baseline'?s.values.map((v,i)=>i<page.historical_count-1?null:v):s.values,
    line:{style:'solid',fill:s.color,width:2.8},marker:{symbol:'none'},valuesFormatCode:'0.000%',xValuesFormatCode:'0.00'}));
  chartSeries.push({name:'Observed',xValues:page.x,values:page.series[0].values.map((v,i)=>i<page.historical_count?v:null),
    line:{style:'solid',fill:ink,width:2.8},marker:{symbol:'none'},valuesFormatCode:'0.000%',xValuesFormatCode:'0.00'});
  if(isCpi)chartSeries.push({name:'2% reference',xValues:page.x,values:page.x.map(()=>.02),
    line:{style:'dashed',fill:'#777777',width:1},marker:{symbol:'none'},valuesFormatCode:'0%',xValuesFormatCode:'0.00'});
  const chart=slide.charts.add('scatter',{
    position:{left:cx,top:cy,width:cw,height:322},
    categories:page.quarters,
    series:chartSeries.map(s=>{
      const indices=s.values.flatMap((value,i)=>value===null?[]:[i]);
      return {...s,categories:indices.map(i=>page.quarters[i]),
        xValues:indices.map(i=>s.xValues[i]),values:indices.map(i=>Number(s.values[i].toFixed(12)))};
    }),
    scatterOptions:{style:'line',varyColors:false},
    hasLegend:false,legend:{position:'bottom',overlay:false,textStyle:{fontSize:16,fill:ink}},
    xAxis:{min:2023,max:2029,majorUnit:1,position:'bottom',numberFormatCode:'0',
      textStyle:{fontSize:15,fill:'#333333'},line:{style:'solid',fill:'#444444',width:1},
      majorGridlines:{style:'solid',fill:'#E6EBEE',width:.8}},
    yAxis:{min:isCpi?.01:-.04,max:isCpi?.0415:.0715,majorUnit:isCpi?.01:.02,position:'left',
      crossesAt:isCpi?.01:-.04,numberFormatCode:'0%',
      title:{text:isCpi?'CPI inflation, year over year':'Real GDP growth, q/q annualized',textStyle:{fontSize:15,fill:'#333333'}},
      textStyle:{fontSize:15,fill:'#333333'},line:{style:'solid',fill:'#444444',width:1},
      majorGridlines:{style:'solid',fill:'#E6EBEE',width:.8}},
    chartFill:'none',chartLine:{fill:'none',width:0},plotAreaFill:'none',plotAreaLine:{fill:'none',width:0},
    dataLabels:{showValue:false},displayBlanksAs:'gap'
  });
  applyPresentationChartFont(chart,{fontFamily:'DejaVu Sans'});
  page.series.forEach((series,i)=>{
    const x=cx+230+i*118;
    box(slide,`legend-line-${i}`,x,cy+389,30,3,series.color);
    text(slide,`legend-label-${i}`,series.name,x+38,cy+380,80,25,11,ink);
  });
  text(slide,'forecast-label','Forecast',cx+cw*.71,cy+18,130,22,11,muted,false,true);
  const sx=821.76,sy=218.88,sw=400.32,sh=408;
  box(slide,'scenario-sidebar',sx,sy,sw,sh,band,muted,'dashed');
  text(slide,'sidebar-heading','2026Q4 Forecast',sx+28.8,sy+24,sw-57.6,25,11,primary,true);
  page.series.forEach((s,i)=>{
    const y=sy+62.4+i*96;
    text(slide,`case-title-${i}`,`${i+1}.  ${s.name}`,sx+28.8,y,sw-57.6,34,17,ink,true);
    const description=i===0?'Export level unchanged.':`Export level ${s.name.slice(1)} lower.`;
    text(slide,`case-description-${i}`,description+`\n${isCpi?'CPI':'GDP growth'}: ${s.q4.toFixed(2)}%`,sx+28.8,y+35.52,sw-57.6,59,14.5);
  });
  text(slide,'sidebar-duration-note','Nominal exports to the US. Lower levels last eight quarters, then recover in 2028Q4.',sx+28.8,sy+355.2,sw-57.6,45,10.5,muted,false,true);
  const source=isCpi?'Source: Statistics Canada 12-10-0127-01 (v1001838700), BoC headline CPI, team p8 SBVAR-X.':'Source: Statistics Canada 12-10-0127-01 and 36-10-0104-01, team p8 SBVAR-X.';
  text(slide,'data-source',source,57.6,643.2,1046.4,22,10,muted,false,true);
  text(slide,'model-note',isCpi?'Medians only. 90% intervals in notebook. All draws retained (50.9% unstable). History ends 2026Q2.':'Medians only. All original draws retained (50.9% unstable). Full export-level recovery in 2028Q4 is imposed.',57.6,665,1046.4,24,9,muted);
  text(slide,'original-page-number',String(index+1),1113.6,668.16,108.48,24,10,muted,false,false,'right');
  slide.speakerNotes.text=packet.notes[index].script+`\n${source}\nFrozen source CSV: ${page.source_csv}\nForecast medians from the original p8 export-extended posterior, sample 2015Q1-2026Q2. Four chains, 20,000 retained draws, all draws retained including 50.935% unstable dynamics. Q3 remains an unobserved baseline forecast. Export levels decline in Q4 for eight quarters and return in 2028Q4. Baseline uses zero future export growth. Native chart values use fractions with percent formatting. GDP is annualized quarter-on-quarter growth, not its level. Full level recovery creates a positive growth pulse. This is a conditional scenario, not identified causal tariff or export-demand effects.`;
}

// Appendix panels use native charts. Solid lines are medians, dashed lines
// are the literal saved 5th/95th percentiles, without posterior filtering.
const orange='#F49E4C',teal='#2D728F',purple='#8E62B8';
const rounded=v=>Number(v.toPrecision(12));
function base(number,subtitle){
 const slide=presentation.slides.add();slide.background.fill='#FFFFFF';
 box(slide,'left-edge',0,0,15.36,H,primary);
 text(slide,'appendix-label','Appendix',57.6,25.92,350,22,10,primary,true);
 text(slide,'appendix-subject','Export and ETR risks',850,25.92,372,22,10,muted,false,false,'right');
 box(slide,'appendix-rule',57.6,55.2,1164.48,4.32,primary);
 const item=packet.notes[number-1];
 text(slide,'slide-title',item.title,57.6,105,1164.48,60,26,ink,true);
 text(slide,'subtitle',subtitle,57.6,175,1164.48,45,12.5,muted,false,true);
 text(slide,'page-number',`A${number-2}`,1120,675,102,20,10,muted,false,false,'right');
 slide.speakerNotes.text=item.script+'\nSource: consolidated notebook notebooks/2026-10-15_export_risk_and_ETR_appendix.ipynb. Evidence SHA256: '+packet.evidence_snapshot_sha256+'\n'+JSON.stringify(packet.provenance);
 return slide;
}
function footer(slide,source,note){
 text(slide,'data-source',source,57.6,639,1164,22,9.5,muted,false,true);
 text(slide,'model-note',note,57.6,665,1040,38,9,muted);
}
function legend(slide,items,y=583){
 const width=items.length===3?255:350,total=width*items.length,left=(W-total)/2;
 items.forEach(([label,color],i)=>{
  box(slide,`legend-line-${i}`,left+i*width,y+10,28,3,color);
  text(slide,`legend-label-${i}`,label,left+i*width+38,y, width-42,27,11,ink);
 });
}
function native(slide,{x,y,w,h,title,unit,groups,range=null,calendar=false,step=false}){
 const series=[];
 for(const g of groups){
  let xs=g.rows.map((r,i)=>calendar?2026.5+i/4:r.horizon),vals=g.rows.map(r=>r.median);
  if(step){const xx=[],yy=[];xs.forEach((v,i)=>{if(i){xx.push(v);yy.push(vals[i-1]);}xx.push(v);yy.push(vals[i]);});xs=xx;vals=yy;}
  for(const q of (g.bounds?['q05','q95']:[])){
   series.push({name:g.name+' '+q,xValues:xs.map(rounded),values:g.rows.map(r=>rounded(r[q])),
    marker:{symbol:'none'},line:{style:'dashed',fill:g.color,width:1},valuesFormatCode:'0.000',xValuesFormatCode:'0.00'});
  }
  series.push({name:g.name,xValues:xs.map(rounded),values:vals.map(rounded),
   marker:{symbol:'none'},line:{style:'solid',fill:g.color,width:2.8},valuesFormatCode:'0.000',xValuesFormatCode:'0.00'});
 }
 const all=series.flatMap(s=>s.values).concat(0),lo=Math.min(...all),hi=Math.max(...all),span=hi-lo||1;
 const min=range?range[0]:lo-span*.08,max=range?range[1]:hi+span*.10;
 if(!step)series.unshift({name:'Zero reference',xValues:calendar?[2026.5,2028.75]:[0,16],values:[0,0],
  marker:{symbol:'none'},line:{style:'solid',fill:'#999999',width:.8},valuesFormatCode:'0.000',xValuesFormatCode:'0.00'});
 const chart=slide.charts.add('scatter',{
  position:{left:x,top:y,width:w,height:h},title,titleTextStyle:{fontSize:19,fill:ink,bold:true},
  series,scatterOptions:{style:'line',varyColors:false},hasLegend:false,
  xAxis:{min:calendar?2026:0,max:calendar?2029:16,majorUnit:calendar?1:4,position:'bottom',
   title:{text:calendar?'Quarterly path, 2026Q3 to 2028Q4':'Quarters after innovation',textStyle:{fontSize:12,fill:muted}},
   numberFormatCode:'0',textStyle:{fontSize:12,fill:muted},line:{fill:'#777777',width:1},
   majorGridlines:{fill:'#E6EBEE',width:.7}},
  yAxis:{min,max,position:'left',crossesAt:min,numberFormatCode:'0.0',
   title:{text:unit,textStyle:{fontSize:13,fill:muted}},textStyle:{fontSize:12,fill:muted},
   line:{fill:'#777777',width:1},majorGridlines:{fill:'#E6EBEE',width:.7}},
  chartFill:'none',chartLine:{fill:'none',width:0},plotAreaFill:'none',plotAreaLine:{fill:'none',width:0},dataLabels:{showValue:false}
 });
 applyPresentationChartFont(chart,{fontFamily:'DejaVu Sans'});return chart;
}
function exportRows(key,variable){return packet.export_effects.filter(r=>r.scenario===key&&r.variable===variable);}
function etrRows(config,measure,variable){return packet.etr_responses.filter(r=>r.configuration===config&&r.measurement===measure&&r.variable===variable).sort((a,b)=>a.horizon-b.horizon);}
// A1: amount path and conversion to the regressor used by the team model.
{
 const slide=base(3,'Canadian nominal merchandise exports to the United States, then full level recovery');
 native(slide,{x:57.6,y:235,w:695,h:335,title:'Export amount relative to baseline',unit:'% difference',calendar:true,step:true,range:[-11,1],groups:[
  {name:'Baseline',color:'#8A949B',rows:packet.levels.map(()=>({median:0}))},
  ...[5,10].map((a,i)=>({name:`-${a}%`,color:[orange,teal][i],rows:packet.levels.map(r=>({median:r[`level_minus${a}_8q`]}))}))]});
 legend(slide,[['Baseline','#8A949B'],['-5%',orange],['-10%',teal]],584);
 text(slide,'assumption-heading','Eight-quarter cases',800,240,400,30,17,ink,true);
 text(slide,'assumption-body','2026Q4 to 2028Q3: lower export amount\n2028Q4: full recovery to baseline\n\nAnnualized growth input on entry:\n-5% level: -18.55%\n-10% level: -34.39%\n\nGrowth is zero while the amount stays lower.',800,282,400,260,14,ink);
 footer(slide,'Source: Statistics Canada 12-10-0127-01, v1001838700. Team p8 SBVAR-X, sample 2015Q1 to 2026Q2.',
  'Q3 remains an unobserved baseline forecast. Amount recovery creates an imposed positive growth pulse. Services are excluded.');
}
// A2: paired intervals are distinct from absolute forecast uncertainty.
{
 const slide=base(4,'Eight-quarter -5% and -10% cases. Solid medians, dashed 90% pointwise interval bounds');
 [['GDP_GROWTH','GDP growth','Annualized q/q, pp'],['CPI_TOTAL','CPI inflation','Year-over-year, pp']].forEach(([v,t,u],i)=>native(slide,{
  x:57.6+i*595,y:235,w:570,h:335,title:t,unit:u,calendar:true,
  groups:[5,10].map((a,j)=>({name:`-${a}%`,color:[orange,teal][j],rows:exportRows(`level_minus${a}_8q`,v),bounds:true}))}));
 legend(slide,[['-5%',orange],['-10%',teal]],584);
 footer(slide,'Source: original p8 export-extended posterior. Every effect uses its matching reference draw.',
  'Y-axis: difference from baseline in pp. Main slides show absolute forecast rates in %. All 20,000 draws retained, 50.935% unstable.');
}
// A3: the date of imposed recovery explains different late-horizon paths.
{
 const slide=base(5,'Export amount 10% below baseline for 2, 4 or 8 quarters from 2026Q4, then full recovery');
 [['GDP_GROWTH','GDP growth','Annualized q/q, pp'],['CPI_TOTAL','CPI inflation','Year-over-year, pp']].forEach(([v,t,u],i)=>native(slide,{
  x:57.6+i*595,y:235,w:570,h:335,title:t,unit:u,calendar:true,
  groups:[2,4,8].map((d,j)=>({name:`${d} quarters`,color:[orange,teal,purple][j],rows:exportRows(`level_minus10_${d}q`,v)}))}));
 legend(slide,[['2 quarters',orange],['4 quarters',teal],['8 quarters',purple]],584);
 footer(slide,'Source: original p8 export-extended posterior. Recovery dates: 2027Q2, 2027Q4 and 2028Q4.',
  'Medians only. Notebook retains 90% paired intervals, both shock sizes and all macro outcomes. Zero growth while the level remains lower.');
}
// A4-A5: all primary macro outcomes and the ETR response, with both measures.
for(const [number,panels] of [[6,[['GDP_GROWTH','GDP growth','Annualized q/q, pp'],['CPI_TOTAL','CPI inflation','Year-over-year, pp'],['ETR','ETR','Percentage points']]],
 [7,[['UNEMP','Unemployment','Percentage points'],['USDCAD','USD/CAD','100 log units'],['POLICY_RATE','Policy rate','Percentage points']]]]){
 const slide=base(number,'+1 pp ETR on impact. Main order, p2. Solid medians, dashed 90% pointwise interval bounds');
 panels.forEach(([v,t,u],i)=>native(slide,{x:57.6+i*396,y:235,w:373,h:335,title:t,unit:u,
  groups:[['Aggregate ETR',teal],['Fixed 2024 weights','#AB3428']].map(([name,color])=>({name,color,rows:etrRows('seven_main_p2_ETR_randomwalk',name,v),bounds:true}))}));
 legend(slide,[['Aggregate ETR',teal],['Fixed 2024 weights','#AB3428']],584);
 footer(slide,'Source: US Census duty/import ratios and original seven-endogenous-variable team SBVAR. Sample 2015Q1 to 2026Q2.',
  'Each draw normalized before quantiles. Future innovations are zero. All draws retained. This is an ETR innovation, not a permanent tariff path.');
}
// A6: same observed ETR data, changed own-lag prior mean.
{
 const slide=base(8,'Fixed 2024 weights, p2 main order. ETR own-lag prior mean one versus zero on identical level data');
 [['GDP_GROWTH','GDP growth','Annualized q/q, pp'],['CPI_TOTAL','CPI inflation','Year-over-year, pp']].forEach(([v,t,u],i)=>native(slide,{
  x:57.6+i*595,y:235,w:570,h:335,title:t,unit:u,
  groups:[['randomwalk','Prior mean 1',teal],['stationary','Prior mean 0',orange]].map(([prior,name,color])=>({name,color,rows:etrRows('seven_main_p2_ETR_'+prior,'Fixed 2024 weights',v),bounds:true}))}));
 legend(slide,[['Prior mean 1',teal],['Prior mean 0',orange]],584);
 footer(slide,'Source: frozen ETR prior comparison. Solid medians, dashed 90% pointwise interval bounds, h0 to h16.',
  'A zero own-lag prior mean does not enforce stable posterior dynamics. Notebook includes both measures and every macro outcome.');
}
// A7: complete ordering grid is in the notebook, with no sign-based selection.
{
 const slide=base(9,'Fixed 2024 weights, main order. p2 research primary, with prespecified p1 and p4 checks');
 [['GDP_GROWTH','GDP growth','Annualized q/q, pp'],['CPI_TOTAL','CPI inflation','Year-over-year, pp']].forEach(([v,t,u],i)=>native(slide,{
  x:57.6+i*595,y:235,w:570,h:335,title:t,unit:u,
  groups:[1,2,4].map((lag,j)=>({name:`p${lag}`,color:[orange,teal,purple][j],rows:etrRows(`seven_main_p${lag}_ETR_randomwalk`,'Fixed 2024 weights',v),bounds:true}))}));
 legend(slide,[['p1',orange],['p2',teal],['p4',purple]],584);
 footer(slide,'Source: frozen ETR sensitivity results. Solid medians, dashed 90% pointwise interval bounds, h0 to h16.',
  'All final computational gates pass. Notebook retains all order/lag choices, both measures and initial failed attempts. Unstable draws remain.');
}
const candidatePath=path.join(workspaceDir,'build/candidate.pptx');
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);
for(const [i,slide] of presentation.slides.items.entries()){
 const png=await presentation.export({slide,format:'png',scale:1});
 await fs.writeFile(path.join(workspaceDir,`build/slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(path.join(workspaceDir,'build/inspection.ndjson'),(await presentation.inspect({kind:'slide,chart,textbox',maxChars:150000})).ndjson);
const result=await finalizePresentation({
 workspaceDir,candidatePath,finalPath:path.join(workspaceDir,'output/US_export_risk_and_ETR_appendix_final.pptx'),
 pythonExecutable:RUNTIME_PYTHON,
 integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),
 explicitTotalSlideCount:9,requiredNativeChartOwnerSlides:[1,2,3,4,5,6,7,8,9],requiredNativeTableOwnerSlides:[],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['DejaVu Sans']},
 layoutArgs:['--expected-slide-size-emu',`${Math.round(W*9525)},${Math.round(H*9525)}`,'--validate-heading-fit'],
 verifyArtifactToolImport:true,receiptPath:path.join(workspaceDir,'build/final_v2.validation.json')
});
console.log(JSON.stringify({finalPath:result.finalPath},null,2));
