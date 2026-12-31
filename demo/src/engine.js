import {SKILLS} from './skills.js';
const escapeRe = s => s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
export const contains=(text,alias)=>new RegExp('(?<![\\w+#])'+escapeRe(alias)+'(?![\\w+#])','i').test(text);
export function analyze(resume,job){
  if(typeof resume!=='string'||typeof job!=='string')throw Error('Resume and job description must be text.');
  resume=resume.trim(); job=job.trim();
  if(!resume||!job)throw Error('Provide resume text or a readable PDF and a job description.');
  if(resume.length>30000||job.length>30000)throw Error('Each text input must be at most 30,000 characters.');
  const matched=[],missing=[],groups=[];
  for(const [category,skills] of Object.entries(SKILLS)){
    const required=Object.keys(skills).filter(name=>skills[name].some(a=>contains(job,a)));
    if(!required.length)continue;
    const present=required.filter(name=>skills[name].some(a=>contains(resume,a)));
    const absent=required.filter(name=>!present.includes(name));
    matched.push(...present);missing.push(...absent);
    groups.push({category,matched:present,missing:absent,total:required.length});
  }
  const required_count=matched.length+missing.length;
  const coverage=required_count?Math.round(matched.length/required_count*100):null;
  const headings=[
    ['Experience',/^\s*(professional |work )?experience\s*[:\-]?\s*$/im],
    ['Education',/^\s*(education|academic background)\s*[:\-]?\s*$/im],
    ['Skills',/^\s*(technical |core )?skills\s*[:\-]?\s*$/im],
    ['Projects',/^\s*(personal |selected )?projects\s*[:\-]?\s*$/im]
  ];
  const checklist=headings.map(([label,pattern])=>({label:label+' heading',present:pattern.test(resume)}));
  checklist.push({label:'Email address detected',present:/[\w.+'-]+@[\w.-]+\.[A-Za-z]{2,}/.test(resume)});
  const suggestions=[];
  if(missing.length)suggestions.push('Review these unmentioned job skills: '+missing.slice(0,8).join(', ')+'. Add them only if you actually have relevant experience.');
  if(matched.length)suggestions.push('Use relevant examples from your work or projects to demonstrate: '+matched.slice(0,5).join(', ')+'.');
  if(!required_count)suggestions.push('No supported technical keywords were detected in the job description. Paste a more detailed technical role description.');
  if(checklist.some(c=>!c.present))suggestions.push('Check resume structure and contact details. Heading detection is approximate; it does not assess formatting or readability.');
  suggestions.push('Review the full job description yourself, including responsibilities, experience levels and non-technical qualifications.');
  return {coverage,required_count,matched,missing,groups,checklist,suggestions};
}
