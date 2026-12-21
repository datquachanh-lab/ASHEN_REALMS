// Exercise the self-contained atlas without a browser or a game client.
const vm=require('node:vm'),assert=require('node:assert/strict');
const html=require('node:fs').readFileSync('review/m5/summit05/journey.html','utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const elements={},location={hash:''};
const ctx={window:{},location,history:{replaceState(a,b,h){location.hash=h}},
    document:{getElementById(k){return elements[k]??={setAttribute(key,value){this[key]=value}}}}};
vm.runInNewContext(script,ctx);
const {pick,map,detail,zoom,floors}=elements;
let count=0;
for(let f=0;f<7;f++){
    floors.onclick({target:{dataset:{f:String(f)}}});
    assert.equal((pick.innerHTML.match(/<option/g)||[]).length,15);
    for(let i=0;i<15;i++){
        pick.onchange({target:{value:String(i)}});
        for(let j=0;j<2;j++){
            assert.equal(pick.value,i);
            assert.equal((detail.innerHTML.match(/<tr>/g)||[]).length,i<6?6:i<11?2:0);
            assert(!/NaN|undefined|Infinity/.test(map.innerHTML+map.viewBox+detail.innerHTML));
            const view=map.viewBox.split(' ').map(Number);
            assert.equal(view.length,4);
            assert(view[2]>0&&view[3]===view[2]);
            const active=map.innerHTML.match(/stroke="#ffd078"/g);
            assert.equal(active.length,1);
            const stamp=map.viewBox+map.innerHTML+detail.innerHTML;
            ctx.window.onhashchange();
            assert.equal(stamp,map.viewBox+map.innerHTML+detail.innerHTML);
            zoom.onclick();
            count++;
        }
    }
}
location.hash='#-5-101-invalid';ctx.window.onhashchange();assert.equal(pick.value,0);
console.log(count,'views and deep links checked');
