const vm=require('vm'),fs=require('fs'),assert=require('assert');
const html=fs.readFileSync(require('path').join(__dirname,'00_Protótipo_TK_Filmes.html'),'utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const els={};const context={console,Date,document:{body:{classList:{toggle(){}}},getElementById(id){return els[id]??=( {innerHTML:'',textContent:'',value:'',showModal(){},close(){}})}},FormData:function(){}};
vm.createContext(context);vm.runInContext(script,context);
function run(s){return vm.runInContext(s,context)}
run('modal=(t,f,h)=>globalThis.handler=h');
run('newLead()');assert(run("handler({name:'Estúdio Horizonte',service:'Vídeo',source:'Instagram'})").includes('duplicidade'));
run("handler({name:'Teste',service:'Vídeo',source:'Instagram'})");assert.equal(run('d.leads.length'),5);
run("approval('CHANGES')");assert(run("handler({comment:' '})").includes('Descreva'));run("handler({comment:'Ajustar cor'})");assert(run('d.changes'));
run('newVersion()');assert(!run('d.approved'));assert.equal(run('d.version'),3);
run("approval('APPROVE')");run('handler({})');assert(run('d.approved'));
run('delivery()');run("handler({evidence:'teste'})");assert.equal(run('d.delivered'),9);
run('cancelContract()');run("handler({reason:'acordo'})");assert.equal(run('d.obligation-d.received+d.refund'),0);
assert(run("handler({reason:'acordo'})").includes('já foi'));
run('retry()');assert(!run('d.fail'));run('retry()');assert(run("d.events[0].includes('já processado')"));
console.log('PASS: 8 verificações de lógica JavaScript em DOM simulado; não é E2E navegador.');
