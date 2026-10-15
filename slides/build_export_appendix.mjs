import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import { GlobalFonts } from '@napi-rs/canvas';

const [dataPath, workspaceDir, SKILL_DIR, RUNTIME_PYTHON, fontDir] = process.argv.slice(2);
if (!fontDir) throw new Error('Usage: build_export_appendix.mjs data.json workspace skill_dir runtime_python font_dir');



const fonts=fontDir;
for(const name of ['verdana.ttf','verdanab.ttf','verdanai.ttf','verdanaz.ttf']){
  GlobalFonts.registerFromPath(path.join(fonts,name),'Verdana');
}
const {applyPresentationChartFont,finalizePresentation}=await import(pathToFileURL(path.join(SKILL_DIR,'container_tools/artifact_tool_utils.mjs')).href);
const packet=JSON.parse(await fs.readFile(dataPath,'utf8'));
const data=packet.main;
const appendixOnly=process.argv.includes('--appendix-only');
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
  sh.text=[{runs:[{run:value,style:{typeface:'Verdana',fontSize:`${size}pt`,bold,italic,color}}]}];
  sh.text.style={fontSize:size*96/72,fontFamily:'Verdana',color,bold,italic,alignment:align,verticalAlignment:'top',insets:0,wrap:true};
  return sh;
}
for(const [index,fullPage] of (appendixOnly?[]:data.pages.filter(p=>p.outcome==='cpi')).entries()){
  const keep=fullPage.quarters.flatMap((q,i)=>q<='2028Q2'?[i]:[]);
  const page={...fullPage,quarters:keep.map(i=>fullPage.quarters[i]),x:keep.map(i=>fullPage.x[i]),
    series:fullPage.series.map(s=>({...s,values:keep.map(i=>s.values[i])}))};
  const slide=presentation.slides.add();slide.background.fill='#FFFFFF';
  box(slide,'left-edge',0,0,15.36,H,primary);
  const sectionLabels=['Overview','Global','Domestic','VAR forecast','Risks','Conclusion'];
  const gap=13.44,seg=(1164.48-gap*5)/6;
  sectionLabels.forEach((label,i)=>{
    const x=57.6+i*(seg+gap);
    text(slide,`section-${i+1}`,`${i+1}  ${label}`,x,25.92,seg,18,8.5,i===4?ink:muted,i===4);
    box(slide,`progress-track-${i}`,x,55.2,seg,4.32,band);
    if(i<4)box(slide,`progress-fill-${i}`,x,55.2,seg,4.32,primary);
    if(i===4){box(slide,'risk-progress',x,55.2,seg*.5,4.32,primary);box(slide,'risk-marker',x+seg*.5-1.92,51.6,3.84,11.52,'#F49E4C');}
  });
  const isCpi=page.outcome==='cpi';
  text(slide,'slide-title',isCpi?'US Export Shock Scenarios':'US Export Shock Scenarios: GDP Growth',57.6,83,1164.48,52,30,ink,true);
  text(slide,'scenario-timing','Canadian exports to the US fall 5% or 10% for eight quarters from 2026Q4, then recover in 2028Q4',57.6,147,1164.48,32,13,muted,false,true);
  // Native chart with transparent plot area over an editable forecast-period band.
  const cx=57.6,cy=194,cw=739.2,ch=424;
  box(slide,'forecast-shading',cx+cw*.675,cy+9,cw*.30,324,band);
  const chartSeries=page.series.map(s=>({name:s.name,xValues:page.x,
    values:s.name==='Baseline'?s.values.map((v,i)=>i<page.historical_count-1?null:v):s.values,
    line:{style:'solid',fill:s.color,width:2.8},marker:{symbol:'none'},valuesFormatCode:'0.000%',xValuesFormatCode:'0.00'}));
  chartSeries.push({name:'Observed',xValues:page.x,values:page.series[0].values.map((v,i)=>i<page.historical_count?v:null),
    line:{style:'solid',fill:ink,width:2.8},marker:{symbol:'none'},valuesFormatCode:'0.000%',xValuesFormatCode:'0.00'});
  if(isCpi)chartSeries.push({name:'2% reference',xValues:page.x,values:page.x.map(()=>.02),
    line:{style:'dashed',fill:'#777777',width:1},marker:{symbol:'none'},valuesFormatCode:'0%',xValuesFormatCode:'0.00'});
  chartSeries.push({name:'2026Q4 initial impact',xValues:[2026.75,2026.75],values:[isCpi?.01:-.04,.0415],
    line:{style:'dashed',fill:'#7C878D',width:1},marker:{symbol:'none'},valuesFormatCode:'0%',xValuesFormatCode:'0.00'});
  const chart=slide.charts.add('scatter',{
    position:{left:cx,top:cy,width:cw,height:364},
    categories:page.quarters,
    series:chartSeries.map(s=>{
      const indices=s.values.flatMap((value,i)=>value===null?[]:[i]);
      return {...s,categories:indices.map(i=>page.quarters[i]),
        xValues:indices.map(i=>s.xValues[i]),values:indices.map(i=>Number(s.values[i].toFixed(12)))};
    }),
    scatterOptions:{style:'line',varyColors:false},
    hasLegend:false,legend:{position:'bottom',overlay:false,textStyle:{fontSize:16,fill:ink}},
    xAxis:{min:2023,max:2028.25,majorUnit:1,position:'bottom',numberFormatCode:'0',
      textStyle:{fontSize:20,fill:'#333333',bold:true},line:{style:'solid',fill:'#444444',width:1},
      majorGridlines:{style:'solid',fill:'#E6EBEE',width:.8}},
    yAxis:{min:isCpi?.01:-.04,max:.0415,majorUnit:isCpi?.01:.02,position:'left',
      crossesAt:isCpi?.01:-.04,numberFormatCode:'0%',
      title:{text:isCpi?'CPI inflation, year over year':'Real GDP growth, q/q annualized',textStyle:{fontSize:22,fill:'#333333',bold:true}},
      textStyle:{fontSize:20,fill:'#333333',bold:true},line:{style:'solid',fill:'#444444',width:1},
      majorGridlines:{style:'solid',fill:'#E6EBEE',width:.8}},
    chartFill:'none',chartLine:{fill:'none',width:0},plotAreaFill:'none',plotAreaLine:{fill:'none',width:0},
    dataLabels:{showValue:false},displayBlanksAs:'gap'
  });
  applyPresentationChartFont(chart,{fontFamily:'Verdana'});
  page.series.forEach((series,i)=>{
    const x=cx+177+i*165;
    box(slide,`legend-line-${i}`,x,cy+410,32,5,series.color);
    text(slide,`legend-label-${i}`,series.name,x+42,cy+398,122,32,15,ink,true);
  });
  text(slide,'forecast-label','Forecast',607,cy+10,120,27,12,muted,true,true,'center');
  text(slide,'impact-quarter-label','2026Q4',550,cy+42,110,22,10,muted,true,false,'center');
  text(slide,'display-end-label','Shown through 2028Q2',cx+cw-225,cy+365,225,22,10,muted,false,true,'right');
  const sx=821.76,sy=180,sw=400.32,sh=478;
  box(slide,'scenario-sidebar',sx,sy,sw,sh,band,muted,'dashed');
  text(slide,'sidebar-heading','Initial impact: 2026Q4',sx+38.4,sy+32,sw-76.8,27,12,primary,true);
  page.series.forEach((s,i)=>{
    const y=sy+65+i*112;
    text(slide,`case-title-${i}`,`${i+1}.  ${s.name}`,sx+38.4,y,sw-76.8,36,19,ink,true);
    const description=i===0?'Exports unchanged.':`Exports ${s.name.slice(1)} lower.`;
    text(slide,`case-description-${i}`,description+`\n${isCpi?'CPI':'GDP growth'}: ${s.q4.toFixed(2)}%`,sx+86.4,y+40,sw-124.8,66,17.5);
  });
  text(slide,'sidebar-duration-note','Nominal US exports. Shown through 2028Q2. Lower levels last eight quarters, with full recovery in 2028Q4.',sx+38.4,sy+397,sw-76.8,72,11.5,muted,false,true);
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
function native(slide,{x,y,w,h,title,unit,groups,range=null,calendar=false,step=false,absolute=false}){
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
 if(!step)series.unshift({name:'Zero reference',xValues:calendar?[2026.5,2028.25]:[0,16],values:[0,0],
  marker:{symbol:'none'},line:{style:'solid',fill:'#999999',width:.8},valuesFormatCode:'0.000',xValuesFormatCode:'0.00'});
 const chart=slide.charts.add('scatter',{
  position:{left:x,top:y,width:w,height:h},title,titleTextStyle:{fontSize:17,fill:ink,bold:true},
  series,scatterOptions:{style:'line',varyColors:false},hasLegend:false,
  xAxis:{min:calendar?2026:0,max:calendar?2028.25:16,majorUnit:calendar?1:4,position:'bottom',
   title:{text:calendar?'Forecast through 2028Q2':'Quarters after innovation',textStyle:{fontSize:10.5,fill:muted,bold:true}},
   numberFormatCode:'0',textStyle:{fontSize:10.5,fill:muted,bold:true},line:{fill:'#777777',width:1},
   majorGridlines:{fill:'#E6EBEE',width:.7}},
  yAxis:{min,max,position:'left',crossesAt:min,numberFormatCode:absolute?'0.0\"%\"':'0.0',
   title:{text:unit,textStyle:{fontSize:11,fill:muted,bold:true}},textStyle:{fontSize:10.5,fill:muted,bold:true},
   line:{fill:'#777777',width:1},majorGridlines:{fill:'#E6EBEE',width:.7}},
  chartFill:'none',chartLine:{fill:'none',width:0},plotAreaFill:'none',plotAreaLine:{fill:'none',width:0},dataLabels:{showValue:false}
 });
 applyPresentationChartFont(chart,{fontFamily:'Verdana'});return chart;
}
function exportRows(key,variable){return packet.export_effects.filter(r=>r.scenario===key&&r.variable===variable);}
function etrRows(config,measure,variable){return packet.etr_responses.filter(r=>r.configuration===config&&r.measurement===measure&&r.variable===variable).sort((a,b)=>a.horizon-b.horizon);}

// One appendix page covers the five primary ETR macro responses and the
// GDP paths for both export-amount cases. Full sensitivity remains in the notebook.
{
 const slide=presentation.slides.add();slide.background.fill='#FFFFFF';
 box(slide,'left-edge',0,0,15.36,H,primary);
 text(slide,'appendix-label','Appendix',57.6,25.92,350,22,10,primary,true);
 box(slide,'appendix-rule',57.6,55.2,1164.48,4.32,primary);
 text(slide,'slide-title','Tariff and Export Risk Scenarios',57.6,83,1164.48,48,28,ink,true);
 text(slide,'subtitle','ETR: +1 pp innovation, p2 main order. Exports: -5% / -10% levels for eight quarters from 2026Q4.',57.6,135,1164.48,28,12,muted,false,true);
 const panels=[['GDP_GROWTH','ETR: GDP growth','Annualized q/q, pp'],
  ['CPI_TOTAL','ETR: CPI inflation','Year-over-year, pp'],
  ['UNEMP','ETR: Unemployment','Percentage points'],
  ['POLICY_RATE','ETR: Policy rate','Percentage points'],
  ['USDCAD','ETR: USD/CAD','100 log units']];
 panels.forEach(([v,t,u],i)=>native(slide,{x:57.6+(i%3)*396,y:185+Math.floor(i/3)*212,w:373,h:202,title:t,unit:u,
  groups:[['Aggregate ETR',teal],['Fixed 2024 weights','#AB3428']].map(([name,color])=>({name,color,rows:etrRows('seven_main_p2_ETR_randomwalk',name,v),bounds:true}))}));
 native(slide,{x:849.6,y:397,w:373,h:202,title:'Exports: GDP growth',unit:'Annualized q/q, %',calendar:true,absolute:true,range:[-4.5,3],
  groups:[['baseline','Baseline','#8A949B'],['level_minus5_8q','-5%',orange],['level_minus10_8q','-10%',teal]].map(([key,name,color])=>({name,color,rows:packet.forecasts.filter(r=>r.variable==='GDP_GROWTH'&&r.scenario===key&&r.quarter<='2028Q2')}))});
 [['Aggregate ETR',teal],['Fixed 2024 weights','#AB3428']].forEach(([label,color],i)=>{
  box(slide,`etr-legend-${i}`,150+i*305,613,25,3,color);
  text(slide,`etr-legend-label-${i}`,label,185+i*305,604,250,24,10.5,ink,true);
 });
 [['Baseline','#8A949B'],['-5%',orange],['-10%',teal]].forEach(([label,color],i)=>{
  box(slide,`export-legend-${i}`,872+i*112,613,22,3,color);
  text(slide,`export-legend-label-${i}`,label,900+i*112,604,82,24,10,ink,true);
 });
 text(slide,'interpretation','ETR: median and 90% bounds, h0-h16, units on axes. Export GDP: absolute growth forecasts through 2028Q2. Eight-quarter shock, recovery in 2028Q4 assumed.',57.6,644,1164.48,28,9,muted);
 text(slide,'source','Source: US Census ETR, StatCan 12-10-0127-01 and 36-10-0104-01. Sample ends 2026Q2. All draws retained, including unstable dynamics. Full checks in notebook.',57.6,674,1164.48,28,9,muted,false,true);
 slide.speakerNotes.text=packet.notes[2].script+'\nEvidence SHA256: '+packet.evidence_snapshot_sha256+'\n'+JSON.stringify(packet.provenance);
}
const candidatePath=path.join(workspaceDir,appendixOnly?'build/appendix-candidate.pptx':'build/combined-candidate.pptx');
await (await PresentationFile.exportPptx(presentation)).save(candidatePath);
for(const [i,slide] of presentation.slides.items.entries()){
 const png=await presentation.export({slide,format:'png',scale:1});
 await fs.writeFile(path.join(workspaceDir,`build/${appendixOnly?'appendix':'combined'}-slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(path.join(workspaceDir,'build/inspection.ndjson'),(await presentation.inspect({kind:'slide,chart,textbox',maxChars:150000})).ndjson);
const result=await finalizePresentation({
 workspaceDir,candidatePath,finalPath:path.join(workspaceDir,appendixOnly?'output/US_export_ETR_appendix_one_page.pptx':'output/US_export_CPI_main_and_appendix.pptx'),
 pythonExecutable:RUNTIME_PYTHON,
 integrityValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL_DIR,'container_tools/inspect_presentation_layout_geometry.py'),
 explicitTotalSlideCount:appendixOnly?1:2,requiredNativeChartOwnerSlides:appendixOnly?[1]:[1,2],requiredNativeTableOwnerSlides:[],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'user_request',families:['Verdana']},
 layoutArgs:['--expected-slide-size-emu',`${Math.round(W*9525)},${Math.round(H*9525)}`,'--validate-heading-fit'],
 verifyArtifactToolImport:true,receiptPath:path.join(workspaceDir,appendixOnly?'build/appendix.validation.json':'build/combined.validation.json')
});
console.log(JSON.stringify({finalPath:result.finalPath},null,2));
