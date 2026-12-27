// Evidence is embedded. Outbound links are text only until explicitly opened.
const info=/* evidence */;
const tracks=/* tracks */;
function element(tag,text,cls){
    const n=document.createElement(tag);
    if(text)n.textContent=text;
    if(cls)n.className=cls;
    return n;
}
function sourceList(r){
    const refs=r.basis.split(/\s+/).filter(Boolean);
    const currentBox=el('references');
    currentBox.hidden=!refs.length;
    currentBox.open=false;
    el('notes').replaceChildren();
    txt('noteSummary','查资料与取舍　'+refs.length+' 项');
    for(const key of refs){
        const q=info.notes[key], item=element('div',null,'observation');
        const head=element('h3');
        head.append(element('span',key),document.createTextNode('　'+q.title));
        item.append(head);
        if(q.text)item.append(element('p',q.text));
        if(q.limit)item.append(element('p',q.limit,'caution'));
        if(q.items)item.append(element('div',q.items,'ids'));
        const more=element(q.sources.length>2?'details':'div');
        if(q.sources.length>2)more.append(element('summary','查看 '+q.sources.length+' 条出处'));
        for (const id of q.sources){
            const ref=info.pages[id];
            const note=element('div',null,'origin');
            note.append(element('span',id));
            const desc=element('div');
            const label=element(ref.url?'a':'span',ref.name+(ref.url?' ↗':''));
            if(ref.url){
                label.href=ref.url;label.target='_blank';label.rel='noopener noreferrer';
                label.referrerPolicy='no-referrer';
            }
            desc.append(label,element('div',[ref.date!=='未知'?ref.date:'日期未详',ref.host||ref.origin].join('　'),'byline'));
            note.append(desc);more.append(note);
        }
        if(key==='OSM'){
            const guide=element('a','查看底图与工程投影 ↗');
            guide.href='../footprints.tsv';guide.target='_blank';guide.rel='noopener';
            more.append(guide);
        }
        item.append(more);el('notes').append(item);
    }
}
function companions(r){
    const box=el('related');
    box.replaceChildren();
    const others=rows.filter(x=>x!==r&&x.code===r.code&&x.frame);
    if(!others.length){hide('related');return;}
    box.append(element('span','同一楼体'));
    for(const entry of others){
        const jump=element('button',entry.shots+'　'+entry.title);
        jump.onclick=()=>{
            if(!filtered.includes(entry)){el('q').value='';el('scope').value='';filter();}
            activate(entry,true);
        };
        box.append(jump);
    }
    show('related');
}
// Search Chinese or Arabic building numbers and inclusive ranges of shot numbers.
function normal(s){
    const digits='零一二三四五六七八九';
    function integer(n){
        if(!n.includes('十'))return digits.indexOf(n);
        const [a,b]=n.split('十');
        return 10*(a?digits.indexOf(a):1)+(b?digits.indexOf(b):0);
    }
    return s.toLowerCase().normalize('NFKC').replace(/\s/g,'')
        .replace(/(?:第)?([一二三四五六七八九十]{1,3})号?教学楼/g,(_,q)=>'教'+integer(q)+'楼')
        .replace(/([教眷学])([一二三四五六七八九十]{1,3})/g,(_,k,q)=>k+integer(q))
        .replace(/(\d+)号?教学楼/g,'教$1楼').replace(/(?:学生宿舍|学生公寓)(\d+)/g,'学$1')
        .replace(/([教眷学]\d+)号楼/g,'$1楼')
        .replace(/([教眷学]\d+)(?=$|[·、，])/g,'$1楼');
}
function rankRecord(r,q){
    if(!q)return 0;
    const target=normal(q);
    const match=s=>normal(s).includes(target);
    let number=q.match(/^第?(\d{1,2})镜(?:头)?$|^镜(?:头)?\s*(\d{1,2})$/);
    if(number){
        const [a,b]=r.shots.split('–').map(Number),k=Number(number[1]||number[2]);
        return a&&k>=a&&k<=(b||a)?1:4;
    }
    if(target===normal(r.code)||normal(r.desc.split(' · ')[0])===target)return 0;
    if((extraViews[r.code]||[]).some(v=>normal(v.key)===target))return 0;
    if(/^\d{1,2}$/.test(target)){
        const [a,b]=r.shots.split('–').map(Number),k=Number(target);
        if(a&&k>=a&&k<=(b||a))return 1;
    }
    if(match(r.desc.split(' · ')[0]))return 1;
    if(match([r.title,r.desc,r.shots].join(' ')))return 2;
    if([r.code,r.sub,r.kind,r.details,r.basis].some(match))return 3;
    return 4;
}
