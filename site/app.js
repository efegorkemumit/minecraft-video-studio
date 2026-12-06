for (const box of document.querySelectorAll('[data-compare]')) {
 const source=box.querySelector('.source'), output=box.querySelector('.output');
 const anchors=window.COMPARISONS[Number(box.dataset.compare)].anchors;
 output.muted=true;
 function map(t){let i=0;while(i<anchors.length-2&&anchors[i+1][0]<=t)i++;const a=anchors[i],b=anchors[i+1];return a[1]+(t-a[0])/Math.max(.00001,b[0]-a[0])*(b[1]-a[1]);}
 let linked=false;
 box.querySelector('.pair-play').addEventListener('click',async()=>{linked=true;output.currentTime=map(source.currentTime);try{await Promise.all([source.play(),output.play()]);}catch(e){linked=false;source.pause();output.pause();}});
 box.querySelector('.pair-pause').addEventListener('click',()=>{linked=false;source.pause();output.pause();output.playbackRate=1;});
 source.addEventListener('timeupdate',()=>{if(!linked)return;const expected=map(source.currentTime);if(Math.abs(output.currentTime-expected)>.28)output.currentTime=expected;const delta=(map(source.currentTime+.12)-expected)/.12;output.playbackRate=Math.max(.5,Math.min(2,delta));});
 source.addEventListener('ended',()=>{linked=false;output.pause();output.playbackRate=1;});
 output.addEventListener('volumechange',()=>{if(!output.muted)source.muted=true;});
 source.addEventListener('volumechange',()=>{if(!source.muted)output.muted=true;});
}
for (const pre of document.querySelectorAll('pre')) {
 const button=document.createElement('button');button.className='copy';button.textContent='Kopyala';button.type='button';button.setAttribute('aria-label','Komutu kopyala');
 button.addEventListener('click',async()=>{const text=pre.querySelector('code').textContent;try{await navigator.clipboard.writeText(text);button.textContent='Kopyalandı';}catch(e){const sel=window.getSelection(),r=document.createRange();r.selectNodeContents(pre.querySelector('code'));sel.removeAllRanges();sel.addRange(r);button.textContent='Seçildi';}setTimeout(()=>button.textContent='Kopyala',1800);});pre.append(button);
}
