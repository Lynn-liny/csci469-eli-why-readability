import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const workspaceDir = path.dirname(fileURLToPath(import.meta.url));
const buildDir = path.join(workspaceDir, '.build');
const outputDir = path.join(workspaceDir, 'output');
const skillDir = process.env.ELIWHY_PRESENTATIONS_SKILL ?? '/home/agent/.codex/skills/builtins/presentations';
const helper = await import(pathToFileURL(path.join(skillDir, 'container_tools/artifact_tool_utils.mjs')));
const draft = process.argv.includes('--layout-draft');
const preview = process.argv.includes('--preview');
const input = process.argv.find(a => a.endsWith('.json')) || path.join(workspaceDir, 'slides_data.json');
const data = draft ? {
  main: {n: '—', title: 'Predicting the level readers perceive', rows: [
    ['Majority baseline','—','—','—'],['Word count','—','—','—'],['Flesch–Kincaid','—','—','—'],
    ['Formula model','—','—','—'],['Add linguistic features','—','—','—'],['Add terminology','—','—','—']],
    callNumber: '—', callTitle: 'Top held-out result', callText: 'See scores once the experiment finishes.', note: 'Results pending.'},
  intended: {n:'—', title: 'Intended-level hit rates by generator', headers: ['Generator','Flesch–Kincaid','Formula model','Full model'], rows:
    [['GPT-4','—','—','—'],['Llama 3.2','—','—','—'],['Qwen 2.5','—','—','—'],['DeepSeek-R1 Distill','—','—','—']], callTitle: 'Strict ordering', callText: 'All three versions, easiest to hardest.', callNumber: '—', note: 'Results pending.'},
  control: {rows:[['Flesch–Kincaid','—','—'],['Full feature model','—','—']], note: 'Results pending.'},
  closing: {title:'What the benchmark can tell us', points:[['Formulas','Compare scores to blind human labels.'],['Coverage','Human labels cover only the GPT-4 outputs.'],['Next step','Collect blind human labels for all four generators.']], judge:'Fixed LLM judge results pending.'},
} : JSON.parse(await fs.readFile(input, 'utf8'));

const agreementPath = path.join(workspaceDir, '../results/annotation/agreement.json');
const pilot = JSON.parse(await fs.readFile(agreementPath, 'utf8'));
const P = {
  w: 1280, h: 720, m: 72, max: 1136,
  ink: '#13252B', text: '#23393D', muted: '#465E61', light: '#F8F6EF',
  white: '#FFFFFF', line: '#D1D9D1', tint: '#E4EFE8', accent: '#125C4C',
  dark: '#102A2D', softWhite: '#DCEDE6', lime: '#D8EEA2', darkM: '#395455',
};
const FONT = 'Liberation Sans';
const ppt = Presentation.create({ slideSize: { width: P.w, height: P.h } });
const ELI = 'Joshi et al. (2025), ELI-Why, https://aclanthology.org/2025.findings-acl.1306/';
const OSE = 'Vajjala and Lučić (2018), OneStopEnglish Corpus, https://aclanthology.org/W18-0535/';
const noLine = { style: 'solid', fill: 'none', width: 0 };

function box(s, name, x, y, w, h, fill) {
  return s.shapes.add({ name, geometry:'rect', position:{left:x,top:y,width:w,height:h}, fill,line:noLine });
}
function tx(s, name, value, x, y, w, h, options={}) {
  const {pt=19, color=P.text, bold=false, italic=false, align='left', wrap='square', vertical='top'}=options;
  if (['Title','Subtitle','Panel heading'].includes(name) && /\.$/.test(value)) throw Error('Heading ends in period: '+value);
  const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:noLine});
  a.text=value;
  a.text.style={typeface:FONT,fontSize:pt+'pt',color,bold,italic,alignment:align,verticalAlignment:vertical,insets:0,autoFit:'none',wrap};
  return a;
}
function note(s,cues,sources) {
  const paragraphs=helper.makeSpeakerNotesParagraphs({cues,sources});
  s.speakerNotes.text=paragraphs.map(p=>({...p,runs:(p.runs??[]).map(r=>
    typeof r==='string'?{run:r,style:{typeface:FONT}}:{...r,textStyle:{...r.textStyle,typeface:FONT}})
  }));
}
function content(title, subtitle) {
  const s=ppt.slides.add();
  s.background.fill=P.light;
  tx(s,'Title',title,P.m,54,P.max,60,{pt:34,bold:true,color:P.ink,wrap:'none'});
  if (subtitle) tx(s,'Subtitle',subtitle,P.m,120,P.max,55,{pt:19,color:P.muted});
  return s;
}
function rule(s,x,y,w,color=P.line) { box(s,'Section rule',x,y,w,1.5,color); }
function head(s,value,x,y,w) {tx(s,'Panel heading',value,x,y,w,32,{pt:18,bold:true,color:P.ink});}
function footer(s, value) {tx(s,'Source footnote',value,P.m,670,P.max,18,{pt:10.5,italic:true,color:P.muted,wrap:'none'});}
function tag(s,label,x,y,w,color=P.accent,pt=12) {
  tx(s,'Section label',label,x,y,w,27,{pt,color,bold:true,wrap:'none'});
}
function tbl(s, values, x, y, widths, rowH, opts={}) {
  const nc=widths.length, nr=values.length;
  const tab=s.tables.add({rows:nr,columns:nc,left:x,top:y,width:widths.reduce((a,b)=>a+b,0),height:rowH*nr,columnWidths:widths,values});
  tab.styleOptions={headerRow:false,totalRow:false,firstColumn:false,lastColumn:false,bandedRows:false,bandedColumns:false};
  tab.borders.assign({style:'solid',width:0,fill:'none'});
  for(let r=0;r<nr;r++){
    tab.rows[r].height=rowH;
    for(let c=0;c<nc;c++) {
      const cell=tab.getCell(r,c);
      const highlight=(opts.highlight??[]).includes(r) || (opts.highlightCells??[]).some(([i,j])=>i===r&&j===c);
      cell.fill=r===0?P.dark:highlight?P.tint:r%2===0?'#F0F2E9':P.light;
      cell.text.style={typeface:FONT,fontSize:(r===0?(opts.headerSize??15):(opts.bodySize??17))+'pt',bold:r===0||highlight,color:r===0?P.white:P.ink,alignment:c===0?'left':'right',verticalAlignment:'middle',wrap:'none'};
    }
  }
  const all=tab.cells.block({row:0,column:0,rowCount:nr,columnCount:nc});
  all.assign({margins:{left:12,right:12,top:7,bottom:7},anchor:'center'});
  return tab;
}
function largeCallout(s,x,y,w,number,title,body) {
  tx(s,'Key metric',number,x,y,w,100,{pt:58,color:P.accent,bold:true,wrap:'none'});
  head(s,title,x,y+102,w);
  rule(s,x,y+142,w);
  tx(s,'Key metric explanation',body,x,y+161,w,151,{pt:18});
}

{
  const s=ppt.slides.add();
  s.background.fill=P.dark;
  box(s,'Cover accent field',906,0,374,720,P.lime);
  tx(s,'Cover question mark','?',922,160,330,388,{pt:250,bold:true,align:'center',color:P.dark,wrap:'none'});
  tag(s,'CSCI-469    IN-CLASS CONFERENCE',P.m,82,680,P.lime,13);
  tx(s,'Title','Who can understand\nthe model’s explanation?',P.m,195,794,170,{pt:51,bold:true,color:P.white});
  tx(s,'Subtitle','Testing readability measures on ELI-Why',P.m,382,780,60,{pt:23,color:P.softWhite});
  rule(s,P.m,527,66,'#74AD93');
  tx(s,'Group', 'Group 16',P.m,553,780,30,{pt:16,bold:true,color:P.lime});
  tx(s,'Authors','Mark Zhang, Charlie He, Tony Dong, and Lynn He',P.m,590,805,45,{pt:16,color:P.softWhite});
  note(s,['Start with a practical question: if we ask a model to explain something to a child, can we verify that it did?','Our focus is whether the readability metric is measuring the audience level a reader actually perceives.'],[ELI,'Group 16 Final Project Proposal, pp. 1–4.']);
}

{
  const s=content('The prompt and the reader can disagree','Why does blue light scatter more than red light in the sky?');
  const x=[P.m,666], w=542;
  const quote=[
    '“Shorter wavelengths of light, like blue and violet, are scattered more”',
    '“Rayleigh scattering is inversely proportional to the fourth power of the wavelength of light”',
  ];
  for(let i=0;i<2;i++){
    tag(s,i===0?'PROMPTED FOR ELEMENTARY':'PROMPTED FOR GRADUATE',x[i],221,w);
    rule(s,x[i],253,w);
    tx(s,'Explanation excerpt',quote[i],x[i],282,w,168,{pt:27,color:P.ink,bold:true});
    tx(s,'Released human label','Readers rated it High School',x[i],475,w,36,{pt:20,bold:true,color:P.accent,wrap:'none'});
  }
  box(s,'Question takeaway field',P.m,552,P.max,55,P.tint);
  tx(s,'Example takeaway','Both excerpts come from GPT-4 answers to the same question.',P.m+16,566,P.max-32,33,{pt:18,color:P.ink});
  footer(s,'Source  Joshi et al., ELI-Why perceived-background companion dataset');
  note(s,['Give listeners a few seconds to compare the two excerpts. The left still assumes that a learner can reason about wavelength. The right adds a mathematical relationship.','The labels come from entire answers, not just these selected excerpts. This pair illustrates the distinction, not the prevalence of mismatch.'],[ELI,'INK-USC, ELI-Why perceived background match, rows keyed by “Why does blue light scatter more than red light in the sky?” https://huggingface.co/datasets/INK-USC/eli-why-perceived-background-match']);
}

{
  const s=content('How we tested readability','Two targets answer different questions');
  const x=[P.m,662], w=546;
  head(s,'Human-perceived level',x[0],195,w);
  head(s,'Intended level',x[1],195,w);
  for(const xi of x) rule(s,xi,229,w);
  tx(s,'Perceived target','Could the metric reproduce the audience level assigned by blind human readers?',x[0],248,w,87,{pt:20});
  tx(s,'Intended target','Could the metric recover the audience named in the generator’s prompt?',x[1],248,w,87,{pt:20});
  tx(s,'Perceived coverage','Published human labels cover GPT-4 only.',x[0],336,w,40,{pt:17,italic:true,color:P.accent});
  tx(s,'Intended sample','1,200 questions × 4 generators × 3 levels',x[1],336,w,40,{pt:17,italic:true,color:P.accent});
  tag(s,'WHAT EACH MEASURE CAN SEE',P.m,415,P.max);
  rule(s,P.m,447,P.max);
  const methodX=[72,353,634,919];
  const method=[
    ['M0','Majority and word count'],
    ['M1','Six classic formulas'],
    ['M2 / M3','Linguistic features and terminology'],
    ['M4','Logistic regression on the features'],
  ];
  method.forEach(([id,label],i)=>{
    tx(s,'Measure family identifier',id,methodX[i],465,260,40,{pt:23,bold:true,color:P.accent});
    tx(s,'Measure family',label,methodX[i],507,250,68,{pt:17});
  });
  tx(s,'Hypothesis','We expected surface formulas to overcall Elementary.',P.m,596,P.max,40,{pt:17,italic:true,color:P.accent});
  footer(s,'Source  Group 16 evaluation design and ELI-Why question-level split');
  note(s,['Split by question: 600 train, 240 development, 360 test. All answers to a question stay in the same partition. The primary human benchmarks use only available published labels.','Fit score thresholds and the term inventory on training data. Tune M4 regularization on development data. The formulas, features, and the same model design are compared on held-out questions.','M2 includes word frequency and shallow syntax. M3 measures density of terms and terms that appear with explanation patterns. The fixed LLM judge is a separate comparator.'],[ELI,'Group 16 normalized dataset manifest, data/data_manifest.json.','Group 16 evaluator, eliwhy_project/experiment.py.']);
}

{
  const s=content(data.main.title,'Held-out ELI-Why explanations with published human labels (n = '+data.main.n+')');
  tbl(s,[['Measure','Accuracy','Macro-F1','Ordinal MAE'],...data.main.rows],P.m,211,[295,127,128,141],50,{highlight:data.main.highlight??[],headerSize:15,bodySize:17});
  largeCallout(s,812,225,396,data.main.callNumber,data.main.callTitle,data.main.callText);
  if(data.main.qualification) tx(s,'Uncertainty',data.main.qualification,P.m,607,P.max,44,{pt:17,italic:true,color:P.muted});
  footer(s,'Source  Group 16 held-out ELI-Why evaluation against released human labels');
  note(s,[data.main.note,'Accuracy counts exact level matches. Macro-F1 gives each level equal weight. Ordinal mean absolute error counts how many levels away a prediction is.','The comparator results apply to the measured sample and rubric. This does not establish that a measure works for generators that the human study did not label.'],['Group 16 test metrics, eliwhy_project/main_results/metrics.csv, perceived target.',ELI]);
}

{
  const s=content(data.intended.title,'Share of test explanations matching the requested audience (n = '+data.intended.n+')');
  tbl(s,[data.intended.headers,...data.intended.rows],P.m,221,[258,172,152,157],60,{headerSize:14.5,bodySize:16,highlightCells:data.intended.highlightCells??[]});
  largeCallout(s,850,225,358,data.intended.callNumber,data.intended.callTitle,data.intended.callText);
  tx(s,'Ranking qualification',data.intended.note,P.m,552,1100,50,{pt:17,italic:true,color:P.muted});
  footer(s,'Source  Group 16 intended-level test results by generator');
  note(s,[data.intended.note,'Intended labels are balanced. A measure can detect relative differences among levels without assigning each version to the correct bin. Strict ordering requires elementary score < high school score < graduate score for a matched question and generator.','No human-supported ranking across all four generators is possible with these released labels.'],['Group 16 intended target files, eliwhy_project/main_results/{ranking,ranking_agreement,ordering}.csv.']);
}

{
  const s=content('A human-written control and a label check','The two checks answer different questions');
  const xr=669;
  head(s,'OneStopEnglish vs. ELI-Why',P.m,196,552);
  head(s,'Blind pilot on 100 explanations',xr,196,539);
  rule(s,P.m,234,547);
  rule(s,xr,234,539);
  tx(s,'Control description','Macro-F1 against each corpus’s assigned tiers',P.m,250,548,39,{pt:17,color:P.muted});
  tx(s,'Pilot description','Exact agreement and quadratic weighted κ',xr,250,539,39,{pt:17,color:P.muted});
  tbl(s,[['Measure','News','ELI-Why'],...data.control.rows],P.m,305,[245,146,156],56,{headerSize:15,bodySize:16});
  const pr=[['A vs. B','A_vs_B_AI'],['A vs. released','A_vs_released'],['B vs. released','B_AI_vs_released']].map(([label,key])=>[
    label, Math.round(pilot.comparisons[key].exact_agreement*100)+'%',pilot.comparisons[key].quadratic_kappa.toFixed(2),
  ]);
  tbl(s,[['Pair','Exact','Weighted κ'],...pr],xr,305,[202,130,207],56,{headerSize:15,bodySize:16});
  tx(s,'Control scope',data.control.callText ?? '171 news versions at editorial learner tiers. Genre and label differences limit the comparison.',P.m,487,547,105,{pt:17});
  tx(s,'Pilot scope','A was participant-reviewed. B was AI-only. A vs. B does not measure human–human agreement.',xr,548,539,86,{pt:17});
  footer(s,'Sources  Vajjala and Lučić, OneStopEnglish Corpus, and Group 16 annotation pilot');
  note(s,[data.control.note,'A and B labeled the same 100 explanations drawn from train and development. B used the text and a level rubric. This is not a second human rater.','B selected Elementary 55 times, compared with 31 in the released labels, so the two label sets have different distributions.'],[OSE,'Group 16 OneStopEnglish intended test metrics, eliwhy_project/control_results/metrics.csv.','Group 16, 100-item annotation agreement, eliwhy_project/results/annotation/agreement.json.']);
}

{
  const s=ppt.slides.add();
  s.background.fill=P.dark;
  tag(s,'TAKEAWAY',P.m,62,P.max,P.lime,13);
  tx(s,'Title',data.closing.title,P.m,100,P.max,75,{pt:39,bold:true,color:P.white,wrap:'none'});
  const x1=P.m, x2=343, ww=855;
  data.closing.points.forEach(([label,description],i)=>{
    const y=220+i*119;
    rule(s,x1,y,P.max,'#42615C');
    tx(s,'Takeaway label',label,x1,y+23,252,48,{pt:22,bold:true,color:P.lime});
    tx(s,'Takeaway detail',description,x2,y+22,ww,85,{pt:21,color:P.white});
  });
  if (data.closing.judge) tx(s,'LLM comparator note',data.closing.judge,P.m,602,P.max,49,{pt:14,color:P.softWhite,italic:true});
  note(s,['Close by returning to who the intended audience is and who can actually understand the explanation.','A development-set example that Flesch–Kincaid called High School but the readers called Elementary explained why lightning arrives before thunder using the faster speed of light. This is one illustrative error, not a frequency estimate.','The analysis benchmarks proxies for reading demand. It does not test learning gains or establish that one system writes better explanations across all four generators.','The highest-value next test is blind human annotation across generators, with at least two independent human raters on overlapping examples.'],['Group 16 results and scope notes, eliwhy_project/main_results/{elementary_calibration,dev_errors}.csv and eliwhy_project/results/annotation.','Fixed-judge evaluation, eliwhy_project/judge_results, when available.']);
}

await fs.mkdir(buildDir,{recursive:true});
await fs.mkdir(outputDir,{recursive:true});
const file=path.join(buildDir,draft?'layout-draft.pptx':'candidate.pptx');
await (await PresentationFile.exportPptx(ppt)).save(file);
for(const [i,slide] of ppt.slides.items.entries()){
  const stem=path.join(buildDir,'slide-'+String(i+1).padStart(2,'0'));
  const blob=await ppt.export({slide,format:'png',scale:1});
  await fs.writeFile(stem+'.png',new Uint8Array(await blob.arrayBuffer()));
}
if (!draft && !preview) {
  const target=process.env.ELIWHY_TALK_OUTPUT ?? path.join(outputDir,'Group16_ELI-Why_Talk.pptx');
  const result=await helper.finalizePresentation({
    workspaceDir,candidatePath:file,finalPath:target,
    pythonExecutable:process.env.CODEX_PRIMARY_RUNTIME_PYTHON,
    integrityValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_package_integrity.py'),
    layoutValidatorPath:path.join(skillDir,'container_tools/inspect_presentation_layout_geometry.py'),
    layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--cover-role','cover','--require-native-table-slide','4','--require-native-table-slide','5','--require-native-table-slide','6'],
    requiredNativeTableOwnerSlides:[4,5,6],explicitTotalSlideCount:7, maxTotalSlideCount:7,
    fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,
    receiptPath:path.join(buildDir,'validation.json'),
  });
  console.log(JSON.stringify(result));
}
