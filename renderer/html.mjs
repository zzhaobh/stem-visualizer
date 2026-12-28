// Storyboards are data only. Both this compiler and Python authoring use the same player.
import { readFile } from 'node:fs/promises';
import { validateStoryboard } from '../schema.js';

const colors = ['blue','teal','amber','violet','rose','cyan'];
const rect = (id,x,y,w,h,attrs={}) => ({type:'rect',id,x,y,w,h,fill:'paper',stroke:'line',...attrs});
const text = (id,x,y,value,attrs={}) => ({type:'text',id,x,y,text:String(value),...attrs});
const line = (id,x,y,x2,y2,attrs={}) => ({type:'line',id,x,y,x2,y2,stroke:'line',...attrs});
const token = (id,x,y,w,h,color,label,attrs={}) => ({type:'token',id,x,y,w,h,color,text:label,...attrs});
const steps = (count,ms) => Array.from({length:count},(_,i)=>Math.round(ms*(i+1)/count)-Math.round(ms*i/count));

// Keep the full text in the step note or hover hint for dense axes and node lists.
function compact(value, units) {
  let out = '', width = 0;
  for (const c of value) {
    width += /[ -~]/.test(c) ? 1 : 2;
    if (width>units) return out+'…';
    out += c;
  }
  return out;
}

function graph(scene) {
  const {nodes,edges} = scene;
  const simple = nodes.length<=3 && (scene.layout==='compare' ||
    edges.length===nodes.length-1 && nodes.slice(1).every((node,i)=>
      edges.some(edge=>edge.from===nodes[i].id && edge.to===node.id)));
  const index = id => nodes.findIndex(n=>n.id===id);
  return steps(nodes.length,scene.durationSeconds*1000).map((ms,i)=>{
    const items = [text('title',560,44,compact(scene.title,66),{size:24,weight:680,hint:scene.title})];
    nodes.forEach(({label,detail},j)=>{
      const x = simple ? (j+0.5)*1080/nodes.length+20 : 275;
      const y = simple ? 214 : 84+(j+.5)*306/nodes.length;
      const w = simple ? 264 : 482;
      const h = simple ? 154 : 44;
      const active = j<=i;
      items.push(rect('n'+j,x-w/2,y-h/2,w,h,{fill:active?'blueSoft':'paper',stroke:active?'blue':'line',hint:detail}),
        text('name'+j,x,y-(simple?16:0),simple?compact(label,19):((j+1)+'  '+compact(label,39)),{
          size:simple?21:18,weight:650,fill:active?'blue':'muted',limit:w-20,hint:label}));
      if (simple) {
        items.push(text('detail'+j,x,y+28,compact(detail,24),{size:16,fill:'muted',hint:detail,limit:w-16}));
      }
    });
    edges.forEach((edge,j)=>{
      const a=index(edge.from), b=index(edge.to);
      const stroke = Math.max(a,b)<=i?'teal':'line';
      if (simple) {
        const x = (a+1)*1080/nodes.length+20;
        items.push(line('e'+j,x-36,214,x+36,214,{arrow:true,stroke,thick:2}),
          text('rel'+j,x,110,compact(edge.label,26),{size:16,hint:edge.label,fill:'muted'}));
      } else {
        const y = 86+(j+.5)*306/edges.length;
        items.push(text('edge'+j,620,y,(a+1)+' → '+(b+1),{fill:stroke==='line'?'muted':stroke,mono:true,weight:700}),
          text('rel'+j,698,y,compact(edge.label,34),{size:16,hint:edge.label,anchor:'start'}));
      }
    });
    const node = nodes[i];
    const relations = edges.filter(e=>Math.max(index(e.from),index(e.to))===i && e.label).map(e=>e.label);
    const detail = [node.label,node.detail,...relations].filter(Boolean).join(' · ');
    return {label:compact(node.label,16),note:detail+'。'+scene.summary,ms,tween:i?300:0,items};
  });
}

function chart(scene) {
  const {series,categories,baseline,type,xLabel,yLabel,yUnit} = scene.chart;
  const max = Math.max(...series.flatMap(s=>s.values));
  const dy = max-baseline || 1;
  const y = value => 328-(value-baseline)/dy*232;
  const width = 896/categories.length;
  const center = j => 166+width*(j+.5);
  const unit = yUnit?' ('+yUnit+')':'';
  return steps(categories.length,scene.durationSeconds*1000).map((ms,i)=>{
    const items = [text('y',36,42,compact(yLabel+unit,29),{anchor:'start',weight:650,hint:yLabel+unit}),
      text('x',615,394,compact(xLabel,62),{size:16,fill:'muted',hint:xLabel})];
    for (let j=0;j<=4;j++) {
      const value = baseline+dy*j/4;
      items.push(line('grid'+j,166,y(value),1062,y(value)),
        text('tick'+j,151,y(value),Number(value.toPrecision(5)),{anchor:'end',mono:true,size:14,fill:'muted'}));
    }
    categories.forEach((category,j)=>items.push(text('cat'+j,center(j),354,compact(category,Math.floor(width/11)-2),
      {size:16,fill:j===i?'blue':'muted',weight:j===i?700:500,hint:category,limit:width-3})));
    series.forEach((s,k)=>{
      const color = colors[k];
      items.push(rect('key'+k,414+220*k,34,15,15,{fill:color,r:4,stroke:'none'}),
        text('series'+k,439+220*k,42,compact(s.label,18),{hint:s.label,anchor:'start',size:16,fill:color,limit:190}));
      s.values.slice(0,i+1).forEach((v,j)=>{
        const tag = k+'.'+j;
        const hint = categories[j]+' · '+s.label+' = '+v+' '+yUnit;
        if (type==='bar') {
          const w = width*.74/series.length;
          items.push(rect('bar'+tag,center(j)-width*.37+k*w+1,y(v),w-2,328-y(v),{
            r:3,fill:color,stroke:'none',hint}));
        } else {
          if (j) items.push(line('line'+tag,center(j-1),y(s.values[j-1]),center(j),y(v),{stroke:color,thick:3}));
          items.push({type:'circle',id:'point'+tag,x:center(j),y:y(v),r:6,fill:color,hint});
        }
      });
    });
    const values = series.map(s=>s.label+' '+s.values[i]+' '+yUnit).join(' · ');
    return {label:compact(categories[i],14),note:scene.title+' · '+categories[i]+' · '+values+'。'+scene.summary,
      ms,tween:i?Math.min(230,ms-1):0,items};
  });
}

export function sparkModel(partitions) {
  const keys = [...new Set(partitions.flat())].sort((a,b)=>Buffer.compare(Buffer.from(a),Buffer.from(b)));
  const packets = [];
  const totals = new Map();
  partitions.forEach((part,source)=>{
    const local = new Map();
    part.forEach((key,i)=>{
      if (!local.has(key)) local.set(key,{key,source,id:source+'-'+i,count:0,dest:keys.indexOf(key)%2});
      local.get(key).count++;
      totals.set(key,(totals.get(key)??0)+1);
    });
    packets.push(...local.values());
  });
  return {keys,packets,totals};
}

function spark(scene) {
  const {partitions,finalHoldSeconds} = scene.technical;
  const {keys,packets,totals} = sparkModel(partitions);
  const source = partitions.map((part,s)=>part.map((key,i)=>({id:s+'-'+i,key,count:1})));
  const combined = source.map((_,s)=>packets.filter(p=>p.source===s));
  const shuffled = [0,1].map(d=>packets.filter(p=>p.dest===d));
  const reduced = shuffled.map(part=>[...new Set(part.map(p=>p.key))].map(key=>({
    key,count:totals.get(key),id:part.find(p=>p.key===key).id
  })));
  const fixed = new Map([['spark','blue'],['data','teal'],['ai','amber']]);
  const rest = colors.filter(c=>!keys.some(key=>fixed.get(key)===c));
  const palette = new Map(keys.map(key=>[key,fixed.get(key)??rest.shift()]));
  const labels = ['映射','本地合并','Shuffle','汇总'];
  const notes = [
    '每条记录映射为 (key, 1)，共 '+partitions.flat().length+' 条。颜色标识 key。',
    '先在各自分区内求和，得到 '+packets.length+' 个局部结果。不同分区里的同名 key 暂时分开。',
    '相同 key 汇入同一个目标分区。按排序后的编号交替分配，仅作示意，不代表实际哈希值。',
    '合并同名 key 的局部计数。'+[...totals].map(([key,n])=>key+' × '+n).join('　·　')
  ];
  const hold = Math.round(finalHoldSeconds*1000);
  const durations = steps(4,scene.durationSeconds*1000-hold);
  durations[3] += hold;
  return labels.map((label,i)=>{
    const items = [text('left',252,34,'输入分区',{fill:'muted',weight:650}),
      text('right',868,34,'目标分区',{fill:'muted',weight:650}),
      line('boundary',560,76,560,380,{dash:'5 6'}),
      text('shuffle',560,34,'SHUFFLE',{fill:'blue',mono:true,weight:700,size:16})];
    for (const left of [true,false]) {
      const rows = left ? (i===0?source:combined) : (i===3?reduced:shuffled);
      const x = left?26:642;
      const rowHeight = 336/rows.length;
      rows.forEach((row,j)=>{
        const y = 62+j*rowHeight;
        const id = (left?'src':'dst')+j;
        items.push(rect(id,x,y,452,rowHeight-10,{r:14}),
          text(id+'-name',x+32,y+rowHeight/2-5,'P'+j,{mono:true,size:16,fill:'muted'}));
      });
    }
    const rows = [source,combined,shuffled,reduced][i];
    rows.forEach((row,j)=>{
      const cols = Math.min(3,row.length);
      const height = 336/rows.length;
      const rowCount = Math.ceil(row.length/cols);
      const pitch = Math.min(50,(height-18)/rowCount);
      if (rowCount && pitch<29) throw Error('Dense Spark partition: split the input for readable HTML.');
      row.forEach(({key,id,count,source},k)=>{
        const x = (i<2?26:642)+250+(k%cols-(cols-1)/2)*126;
        const y = 62+height*(j+.5)-5+(Math.floor(k/cols)-(rowCount-1)/2)*pitch;
        const target = i===0 ? combined[j].find(p=>p.key===key) : i===2 ? reduced[j].find(p=>p.key===key) : null;
        const mergeInto = target && target.id!==id ? 'p'+target.id : undefined;
        // Opposing transfers otherwise occupy the same point halfway across the boundary.
        const arc = i===2 && source!==j ? (j===0 ? -50 : 50) : 0;
        const displayKey = compact(key,7);
        items.push(token('p'+id,x,y,118,Math.min(40,pitch-4),palette.get(key),displayKey+' · '+count,
          {size:16,transit:true,arc,mergeInto,hint:key+' × '+count+' · P'+j}));
      });
    });
    return {label,note:notes[i],items,ms:durations[i],tween:i===0?0:i===3?durations[3]-hold:
      Math.min(i===2?1200:600,durations[i]-1)};
  });
}

// Keep the verifier's trusted shell identical to both the Python and Node exports.
export async function playerTemplate() {
  const [source, colors] = await Promise.all([
    readFile(new URL('../stemviz/player.html', import.meta.url), 'utf8'),
    readFile(new URL('../stemviz/palette.json', import.meta.url), 'utf8'),
  ]);
  const palettes = JSON.parse(colors);
  return source.replace(/\/\* palette:(light|dark) \*\//g, (_, name) =>
    Object.entries(palettes[name]).map(([key, color]) => '--' + key + ':' + color + ';').join(''));
}

export async function renderHtml(input,theme='light') {
  const story = validateStoryboard(input);
  if (!['light','dark'].includes(theme)) throw Error('Invalid HTML theme');
  const technical = story.scenes[0].layout==='technical';
  const sequence = story.scenes.flatMap((scene,i)=>{
    const frames = scene.technical ? spark(scene) : scene.chart ? chart(scene) : graph(scene);
    for (const frame of frames) for (const item of frame.items) {
      item.id = i+':'+item.id;
      if (item.mergeInto) item.mergeInto = i+':'+item.mergeInto;
    }
    return frames;
  });
  const film = {title:story.title,topic:technical?'Spark   /   reduceByKey':'STEM   /   分镜',
    source:story.source,theme,badge:technical?'合成示例 · 路由仅作示意':'根据所给分镜逐步显示',
    variants:[{name:'默认',steps:sequence}]};
  const template = await playerTemplate();
  const marker = '<script type="application/json" id="film"></script>';
  const data = JSON.stringify(film).replaceAll('<','\\u003c');
  if (!template.includes(marker)) throw Error('Missing player placeholder');
  const document = template.replace(marker,()=>marker.replace('</script>',()=>data+'</script>'));
  const metrics = {durationMs:sequence.reduce((n,s)=>n+s.ms,0),steps:sequence.length,bytes:Buffer.byteLength(document)};
  if (technical) metrics.finalHoldMs=sequence.at(-1).ms-sequence.at(-1).tween;
  return {document,metrics};
}

// The Host advertises only fixed GIF templates. Standalone authoring also accepts Python designs.
export function htmlPlan(plan,brief) {
  const example = ['grpo','fsdp','moe'].find(name=>brief.toLowerCase().includes(name));
  const topic = [
    [/grpo|组内标准化/i,'grpo_ruler'], [/moe|专家合并/i,'moe_balance'],
    [/attention|注意力/i,'attention'], [/softmax|温度缩放/i,'softmax'],
    [/layer[ _-]?norm|层归一化/i,'layernorm'], [/\bppo\b|策略裁剪/i,'ppo'],
    [/momentum|动量/i,'momentum'], [/\bmuon\b/i,'muon'],
  ].find(([pattern])=>pattern.test(brief))?.[1];
  const math = topic || /公式|数学直觉|几何证明|归一化|equation|formula|geometric proof/i.test(brief);
  const custom = math || example || /张量|自定义|tensor|python|attention|梯度|参数分片/i.test(brief);
  const design = {label:'Python 自由创作',description:'用 stemviz 编排关键帧，生成独立 HTML'};
  const choices = plan.intake.questions.find(q=>q.id==='representation');
  if (custom) {
    choices.options[0].label = choices.options[0].label.replace('（推荐）','');
    choices.options.unshift({...design,label:design.label+'（推荐）'});
    plan.intake.defaults.representation = design.label;
    plan.recommendedLanguages = ['python'];
  } else choices.options.push(design);
  plan.relationshipPlan = {...plan.relationshipPlan,
    exportPolicy:'Produce a self-contained HTML document for each coherent animation. Include the source script or storyboard.',
    capabilities:'Use Python and stemviz for arbitrary layouts, multiple views and computed scenarios. Fixed storyboards support progressive graphs, charts and Spark.'};
  plan.motionPlan = {...plan.motionPlan,guide:'docs/html-authoring.md',
    example:example ? 'examples/'+example+'.py' : undefined,
    defaultDeliverables:['standalone HTML','layout and timing report'],
    backendPolicy:'Author reviewed local Python scripts with stemviz or render a validated storyboard. Never run code embedded in input data.',
    sceneContract:'Use one canvas, stable IDs and a deterministic timeline. Separately explain copies, moves and merges.',
    process:['Check the source and invariants.','Choose an existing example or build a new Python scene.',
      'Inspect states and transitions.','Run scripts/verify-html.mjs and review the numbers.'],
    scope:'Interactive HTML by default. GIF available for bounded storyboards.'};
  if (math) {
    const script = ['grpo_ruler','moe_balance'].includes(topic) ? topic : 'math_gallery';
    const argument = script==='math_gallery' ? topic : undefined;
    plan.motionPlan.experiment = {
      guide:'docs/math-intuition.md',
      example:topic ? 'examples/'+script+'.py' : undefined,
      argument,
      prompt:'Ask for a prediction. Fix the controls, vary one quantity and link formula terms to geometry. Check a new case.',
    };
    if (topic && (!example || /公式|直觉|为什么|几何|归一化|标准化|重心|加权|intuition|why/i.test(brief))) {
      plan.motionPlan.example = plan.motionPlan.experiment.example;
      plan.motionPlan.guide = plan.motionPlan.experiment.guide;
      plan.motionPlan.sceneContract = 'Use one sampled parameter shared by the equation, geometric views and invariant checks.';
    }
  }
  plan.checklist = ['Choose a source-backed question and identify stable entities.',
    'Bind labels, movement and numerical projections to the same state.',
    'Check the results against the source including units, dimensions and negations.',
    'Verify all variants and inspect the actual HTML.'];
  plan.limitations = ['Variants are precomputed states.','Imported graphs show relationships, with no implicit data movement.'];
  return plan;
}
