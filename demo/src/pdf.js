import {getDocument, GlobalWorkerOptions} from 'pdfjs-dist';
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
GlobalWorkerOptions.workerSrc=workerUrl;
export async function extractPdf(file){
  if(!file)throw Error('Choose a PDF first.');
  if(file.size>5*1024*1024)throw Error('PDF must be no larger than 5 MB.');
  const buffer=await file.arrayBuffer();
  if(new TextDecoder().decode(buffer.slice(0,5))!=='%PDF-')throw Error('Choose a valid PDF document.');
  const task=getDocument({data:buffer,isEvalSupported:false,stopAtErrors:true});
  let pdf;
  try{
    pdf=await task.promise;
    if(pdf.numPages>20)throw Error('Use an unencrypted PDF with at most 20 pages.');
    let pages=[];
    for(let i=1;i<=pdf.numPages;i++){
      const page=await pdf.getPage(i);
      const content=await page.getTextContent();
      pages.push(content.items.map(item=>('str' in item?item.str+(item.hasEOL?'\n':' '):'')).join(''));
    }
    const text=pages.join('\n').trim();
    if(!text)throw Error('No readable text found. Scanned PDFs are not supported; paste the text instead.');
    return text;
  }catch(e){
    if(e?.name==='PasswordException')throw Error('Use an unencrypted, password-free PDF.');
    if(e?.message?.startsWith('Use an')||e?.message?.startsWith('No readable'))throw e;
    throw Error('Could not read the PDF. Paste your resume text instead.');
  }finally{await task.destroy()}
}
